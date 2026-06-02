"""Push enriched leads to a sequencer (HeyReach or Instantly).

HeyReach  — POST https://api.heyreach.io/api/public/list/AddLeadsToListV2
            Auth header: X-API-KEY
            Lead shape: {firstName, lastName, profileUrl}
            Batch size: 100 per request

Instantly — POST https://api.instantly.ai/api/v2/leads/bulk-create
            Auth header: Authorization: Bearer <key>
            Lead shape: {email, first_name, last_name, company_name}
            Batch size: 1000 per request

Keys: HEYREACH_API_KEY / INSTANTLY_API_KEY (from .env or environment)
"""
import argparse
import csv
import os
import sys
import time

import requests
from dotenv import load_dotenv

load_dotenv()

HEYREACH_BASE = "https://api.heyreach.io/api/public"
INSTANTLY_BASE = "https://api.instantly.ai"
SLEEP_BETWEEN_BATCHES = 0.5


def split_name(full_name: str) -> tuple[str, str]:
    parts = full_name.strip().split(None, 1)
    if len(parts) == 2:
        return parts[0], parts[1]
    return full_name.strip(), ""


def push_heyreach(rows: list[dict], list_id: int, linkedin_col: str,
                  name_col: str) -> tuple[int, int]:
    key = os.environ.get("HEYREACH_API_KEY", "")
    if not key:
        sys.exit("HEYREACH_API_KEY not set. Add it to your .env file or environment.")

    session = requests.Session()
    session.headers.update({"Content-Type": "application/json", "X-API-KEY": key})

    pushed = failed = 0
    batch_size = 100

    for start in range(0, len(rows), batch_size):
        batch_rows = rows[start:start + batch_size]
        leads = []
        for row in batch_rows:
            profile_url = row.get(linkedin_col, "").strip()
            if not profile_url:
                failed += 1
                continue
            first, last = split_name(row.get(name_col, ""))
            leads.append({"firstName": first, "lastName": last, "profileUrl": profile_url})

        if not leads:
            continue

        try:
            resp = session.post(
                f"{HEYREACH_BASE}/list/AddLeadsToListV2",
                json={"listId": list_id, "leads": leads},
                timeout=30,
            )
            if resp.status_code == 200:
                pushed += len(leads)
                print(f"  batch {start // batch_size + 1}: pushed {len(leads)} leads  OK")
            else:
                failed += len(leads)
                print(f"  batch {start // batch_size + 1}: HTTP {resp.status_code} — {resp.text[:200]}")
        except Exception as exc:
            failed += len(leads)
            print(f"  batch {start // batch_size + 1}: error — {exc}")

        time.sleep(SLEEP_BETWEEN_BATCHES)

    return pushed, failed


def push_instantly(rows: list[dict], campaign_id: str, email_col: str,
                   name_col: str, company_col: str,
                   include_unsendable: bool) -> tuple[int, int]:
    key = os.environ.get("INSTANTLY_API_KEY", "")
    if not key:
        sys.exit("INSTANTLY_API_KEY not set. Add it to your .env file or environment.")

    session = requests.Session()
    session.headers.update({
        "Content-Type": "application/json",
        "Authorization": f"Bearer {key}",
    })

    pushed = failed = 0
    batch_size = 1000
    eligible = []

    for row in rows:
        email = row.get(email_col, "").strip()
        sendable = row.get("sendable", "").lower()
        if not email:
            continue
        if not include_unsendable and sendable != "true":
            continue
        first, last = split_name(row.get(name_col, ""))
        eligible.append({
            "email": email,
            "first_name": first,
            "last_name": last,
            "company_name": row.get(company_col, "").strip(),
        })

    for start in range(0, len(eligible), batch_size):
        batch = eligible[start:start + batch_size]
        try:
            resp = session.post(
                f"{INSTANTLY_BASE}/api/v2/leads/bulk-create",
                json={"campaign": campaign_id, "leads": batch},
                timeout=30,
            )
            if resp.status_code in (200, 201):
                pushed += len(batch)
                print(f"  batch {start // batch_size + 1}: pushed {len(batch)} leads  OK")
            else:
                failed += len(batch)
                print(f"  batch {start // batch_size + 1}: HTTP {resp.status_code} — {resp.text[:200]}")
        except Exception as exc:
            failed += len(batch)
            print(f"  batch {start // batch_size + 1}: error — {exc}")

        time.sleep(SLEEP_BETWEEN_BATCHES)

    return pushed, failed


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Push enriched leads to HeyReach (LinkedIn) or Instantly (email)"
    )
    ap.add_argument("--input", required=True, help="Enriched CSV path")
    ap.add_argument("--to", required=True, choices=["heyreach", "instantly"],
                    help="Destination sequencer")
    ap.add_argument("--list-id", type=int, default=0,
                    help="HeyReach list ID (required for --to heyreach)")
    ap.add_argument("--campaign-id", default="",
                    help="Instantly campaign ID (required for --to instantly)")
    ap.add_argument("--linkedin-col", default="linkedin_url",
                    help="Column with LinkedIn profile URL (default: linkedin_url)")
    ap.add_argument("--email-col", default="email",
                    help="Column with email address (default: email)")
    ap.add_argument("--name-col", default="name",
                    help="Column with full name (default: name)")
    ap.add_argument("--company-col", default="company_guess",
                    help="Column with company name (default: company_guess)")
    ap.add_argument("--include-unsendable", action="store_true",
                    help="Push rows even when sendable != true (Instantly only)")
    args = ap.parse_args()

    with open(args.input, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    print(f"Loaded {len(rows)} rows from {args.input}")
    print(f"Destination: {args.to}")

    if args.to == "heyreach":
        if not args.list_id:
            sys.exit("--list-id is required for --to heyreach")
        pushed, failed = push_heyreach(rows, args.list_id, args.linkedin_col, args.name_col)
    else:
        if not args.campaign_id:
            sys.exit("--campaign-id is required for --to instantly")
        pushed, failed = push_instantly(rows, args.campaign_id, args.email_col,
                                        args.name_col, args.company_col,
                                        args.include_unsendable)

    print(f"\n=== DONE ===")
    print(f"  pushed : {pushed}")
    print(f"  failed : {failed}")


if __name__ == "__main__":
    main()
