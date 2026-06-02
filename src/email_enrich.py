"""Email enrichment via LeadMagic.

For each row in the input CSV, resolution order:
  1. If a LinkedIn profile URL is present, call LeadMagic email-finder
     (POST /v1/people/email-finder) with just {"profile_url": <url>}.
     Response field: "email".  email_provider = "leadmagic-profile".
  2. If step 1 yields no email AND a company/domain is available, fall back
     to name + company/domain lookup via the same endpoint.
     email_provider = "leadmagic-company".
  3. Validate the found email via POST /v1/people/email-validation.

Appends columns to every row (preserving all originals):
  email, email_status, sendable, email_provider

sendable=true when email_status == "valid"
(LeadMagic validate returns "valid" | "invalid" | "unknown"; only "valid"
indicates a deliverable mailbox and is safe to send.)

Key: LEADMAGIC_API_KEY (required)
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.request

from dotenv import load_dotenv

load_dotenv()

# Windows consoles default to cp1252 and crash when a scraped name contains an
# emoji or other non-Latin-1 character. Force UTF-8 so progress output is safe.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

BASE_URL = "https://api.leadmagic.io"
PROVIDER_PROFILE = "leadmagic-profile"
PROVIDER_COMPANY = "leadmagic-company"
SENDABLE_STATUSES = {"valid"}
SLEEP_BETWEEN = 0.3  # seconds - polite rate limiting (LM allows 3k/min)


def load_key() -> str:
    key = os.environ.get("LEADMAGIC_API_KEY", "")
    if not key:
        sys.exit("LEADMAGIC_API_KEY not set. Add it to your .env file or environment.")
    return key


def split_name(full_name: str) -> tuple[str, str]:
    parts = full_name.strip().split(None, 1)
    if len(parts) == 2:
        return parts[0], parts[1]
    return full_name.strip(), ""


def _post(url: str, payload: dict, headers: dict) -> dict:
    """POST JSON payload; return parsed response or error dict."""
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            if exc.code == 402:
                return {"error": "insufficient_credits"}
            if exc.code in (429, 503, 504):
                time.sleep(2 ** attempt)
                continue
            return {"error": f"http_{exc.code}"}
        except Exception as exc:
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            return {"error": str(exc)}
    return {"error": "retries_exhausted"}


def find_email_by_profile(linkedin_url: str, headers: dict) -> dict:
    """Call LeadMagic email-finder with only a LinkedIn profile URL."""
    return _post(f"{BASE_URL}/v1/people/email-finder", {"profile_url": linkedin_url}, headers)


def find_email_by_company(first: str, last: str, company: str, domain: str, headers: dict) -> dict:
    """Call LeadMagic email-finder with name + company/domain."""
    payload: dict = {"first_name": first, "last_name": last}
    if domain:
        payload["domain"] = domain
    else:
        payload["company_name"] = company
    return _post(f"{BASE_URL}/v1/people/email-finder", payload, headers)


def validate_email(email: str, headers: dict) -> str:
    data = _post(f"{BASE_URL}/v1/people/email-validation", {"email": email}, headers)
    if "error" in data:
        return "error"
    return data.get("email_status", "unknown").lower()


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Enrich leads with emails via LeadMagic find + validate"
    )
    ap.add_argument("--input", required=True, help="Input CSV path")
    ap.add_argument("--output", required=True, help="Output CSV path")
    ap.add_argument("--name-col", default="name", help="Column with full name (default: name)")
    ap.add_argument("--company-col", default="company_guess",
                    help="Column with company name (default: company_guess)")
    ap.add_argument("--domain-col", default="",
                    help="Optional column with known domain (skips company-name lookup)")
    ap.add_argument("--linkedin-col", default="linkedin_url",
                    help="Column with LinkedIn profile URL (default: linkedin_url); "
                         "tried first before name+company fallback")
    args = ap.parse_args()

    key = load_key()
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": key,
    }

    with open(args.input, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            sys.exit(f"Empty or unreadable CSV: {args.input}")
        rows = list(reader)
        orig_fields = list(reader.fieldnames)

    total = len(rows)
    n_found = 0
    n_sendable = 0
    new_cols = ["email", "email_status", "sendable", "email_provider"]
    out_fields = orig_fields + [c for c in new_cols if c not in orig_fields]

    enriched = []
    for i, row in enumerate(rows, 1):
        name = row.get(args.name_col, "").strip()
        company = row.get(args.company_col, "").strip()
        domain = row.get(args.domain_col, "").strip() if args.domain_col else ""
        linkedin_url = row.get(args.linkedin_col, "").strip() if args.linkedin_col else ""

        has_linkedin = bool(linkedin_url)
        has_company = bool(company or domain)

        if not has_linkedin and (not name or not has_company):
            print(f"  [{i}/{total}] skip - missing linkedin and (name or company)")
            row.update({"email": "", "email_status": "skipped", "sendable": "false",
                        "email_provider": ""})
            enriched.append(row)
            continue

        first, last = split_name(name) if name else ("", "")

        # --- Step (a): try LinkedIn profile URL first ---
        email = ""
        provider = ""
        find_data: dict = {}

        if has_linkedin:
            print(f"  [{i}/{total}] {name or linkedin_url} [profile] ...", end=" ", flush=True)
            find_data = find_email_by_profile(linkedin_url, headers)
            if "error" not in find_data:
                email = find_data.get("email", "")
            if email:
                provider = PROVIDER_PROFILE

        # --- Step (b): fall back to name + company/domain ---
        if not email and name and has_company:
            if has_linkedin:
                print(f"no email, trying company ...", end=" ", flush=True)
            else:
                print(f"  [{i}/{total}] {name} @ {domain or company} [company] ...", end=" ", flush=True)
            find_data = find_email_by_company(first, last, company, domain, headers)
            if "error" not in find_data:
                email = find_data.get("email", "")
            if email:
                provider = PROVIDER_COMPANY

        # Handle find errors / not found
        if not email:
            err = find_data.get("error", "")
            if err:
                print(f"find error: {err}")
                row.update({"email": "", "email_status": "error", "sendable": "false",
                            "email_provider": provider or ""})
            else:
                print("not found")
                row.update({"email": "", "email_status": "not_found", "sendable": "false",
                            "email_provider": provider or ""})
            enriched.append(row)
            time.sleep(SLEEP_BETWEEN)
            continue

        n_found += 1
        status = validate_email(email, headers)
        is_sendable = status in SENDABLE_STATUSES
        if is_sendable:
            n_sendable += 1

        print(f"found ({status}) [{provider}]")
        row.update({"email": email, "email_status": status,
                    "sendable": str(is_sendable).lower(), "email_provider": provider})
        enriched.append(row)
        time.sleep(SLEEP_BETWEEN)

    with open(args.output, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=out_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(enriched)

    print(f"\n=== DONE ===")
    print(f"  total rows : {total}")
    print(f"  found      : {n_found}")
    print(f"  sendable   : {n_sendable}  (status == 'valid')")
    print(f"  -> {args.output}")


if __name__ == "__main__":
    main()
