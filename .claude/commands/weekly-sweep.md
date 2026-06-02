# /weekly-sweep — Weekly competitor engager sweep

Run the linkedin-warm-leads pipeline across a list of target profiles on a weekly cadence. Work through this in order. Confirm with the user before spending Apify credits.

---

## Step 1 — Read the target list

Read `targets.txt` from the repo root. One LinkedIn profile URL per line. Lines starting with `#` are comments, skip them. These are the competitor founders, influencers, and thought leaders whose audiences overlap with the user's buyers.

If `targets.txt` does not exist, copy `targets.example.txt` to `targets.txt`, then ask the user to fill it in and stop.

---

## Step 2 — Confirm scope and cost

Count the profiles. Each profile is one `run.py` pass, roughly $2–4 in Apify credits. Tell the user the total estimated cost and how many profiles will run. Wait for confirmation before proceeding.

Confirm `icp.yaml` exists. If not, tell the user to run `python setup_icp.py` first and stop.

---

## Step 3 — Run the pipeline for each profile

For each profile URL in `targets.txt`, run the pipeline with a dated slug so runs never collide:

```bash
python run.py \
  --profile <url> \
  --slug <profile-handle>-<YYYY-MM-DD> \
  --icp icp.yaml
```

Derive `<profile-handle>` from the URL (the part after `/in/`). Use today's date for `<YYYY-MM-DD>`.

Run them one at a time. If a run fails, note it and continue with the rest. Do not stop the whole sweep for one bad profile.

---

## Step 4 — Deduplicate against what you have already seen

Maintain `output/seen_urls.txt` (one engager profile URL per line). After each run:

1. Read the new `output/<slug>/ranked_engagers.csv`.
2. Drop any row whose engager profile URL is already in `seen_urls.txt`.
3. Append the surviving URLs to `seen_urls.txt`.

This is what makes the weekly cadence worth running: you only ever look at people you have not worked yet.

---

## Step 5 — Merge and report

Combine the deduplicated rows from every profile into one `output/weekly-<YYYY-MM-DD>.csv`, sorted by `rank_score` descending. Then summarize for the user:

- Total new engagers this week
- How many scored `icp_fit` 4 or 5
- Which profile produced the most qualified leads
- The top 10 rows (name, title, company, fit, what they engaged with)

---

## Step 6 — Optional: enrich and push

Ask the user if they want emails and a push to their sequencer. If yes:

```bash
python src/email_enrich.py \
  --input output/weekly-<YYYY-MM-DD>.csv \
  --output output/weekly-<YYYY-MM-DD>-enriched.csv

python src/push.py \
  --input output/weekly-<YYYY-MM-DD>-enriched.csv \
  --to heyreach \
  --list-id <list-id>
```

Only `sendable=true` rows are pushed to Instantly by default. Pass `--include-unsendable` to push every row with an email address.

---

## Cadence

Run this every Monday. New posts every week means new engagers every week. The list refills itself.
