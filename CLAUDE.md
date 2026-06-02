# linkedin-warm-leads - Claude Code Orchestrator

You are helping a user run the linkedin-warm-leads pipeline end to end. Work through the steps below in order. At each step, confirm before moving to the next.

---

## Step 1 - Verify environment

Check Python version and required keys.

```bash
python --version   # need 3.11+
```

Check that `.env` exists and contains at minimum:
- `APIFY_TOKEN` (required for harvest)
- `OPENAI_API_KEY` (required for ICP derivation and ranking)

Optional keys (only needed for later steps):
- `FIRECRAWL_API_KEY` - only if using `--domain` mode to auto-derive ICP
- `LEADMAGIC_API_KEY` - only for email enrichment
- `HEYREACH_API_KEY` - only for LinkedIn push
- `INSTANTLY_API_KEY` - only for email push

If `.env` doesn't exist: `cp .env.example .env` then ask the user to add their keys.

Install dependencies if not already done:
```bash
pip install -r requirements.txt
```

---

## Step 2 - Build the ICP

Ask the user: do they have an `icp.yaml` already, or do they need to create one?

If they need one, run the interactive intake:

```bash
python setup_icp.py
```

This asks 8 questions (job titles, industries, company size, geos, buying triggers, disqualifiers). If `OPENAI_API_KEY` is set, it offers to clean and summarize answers with gpt-4.1-mini before writing `icp.yaml`.

If they want to auto-derive ICP from their website instead, skip this step and use `--domain` in Step 4.

---

## Step 3 - Confirm the target profile

Ask the user: which LinkedIn profile URL do they want to harvest?

This should be the profile of a competitor founder, influencer, or thought leader whose audience overlaps with the user's buyers. Example: `https://www.linkedin.com/in/some-founder`

Also agree on a short slug for this run (e.g. `founder-run-1`). This becomes the output folder name.

---

## Step 4 - Run the pipeline

With ICP file:
```bash
python run.py \
  --profile <linkedin-url> \
  --slug <slug> \
  --icp icp.yaml
```

With auto-derived ICP (requires FIRECRAWL_API_KEY):
```bash
python run.py \
  --profile <linkedin-url> \
  --slug <slug> \
  --domain yourdomain.com
```

Optional flags worth knowing:
- `--max-reactions 200 --max-comments 100` to pull a larger engager pool (costs more)
- `--posted-limit week` to narrow to recent posts only
- `--enrich` to also pull company-level data on top engagers

The run takes 2-5 minutes. Watch the status output - it polls Apify every 8 seconds until the actor completes.

---

## Step 5 - Review ranked_engagers.csv

Output is at `output/<slug>/ranked_engagers.csv`.

Open it and look at the top rows. Key columns:
- `rank` - overall rank (1 = best fit)
- `icp_fit` (1-5) - semantic match to the ICP titles/industries
- `intent` (high/medium/low) - buying intent from comment text; reaction weight if no comment
- `rank_score` - composite score used for ordering
- `comment_excerpt` - first 160 chars of their comment if they left one

Ask the user: are they satisfied with the top results? Do the titles/companies match who they sell to?

---

## Step 6 - Email enrichment (optional)

If the user wants to find work emails for the ranked leads:

```bash
python src/email_enrich.py \
  --input output/<slug>/ranked_engagers.csv \
  --output output/<slug>/enriched.csv
```

Requires `LEADMAGIC_API_KEY`. Adds `email`, `email_status`, `sendable`, `email_provider` columns. `sendable=true` means verified deliverable address.

---

## Step 7 - Push to sequencer (optional)

**HeyReach (LinkedIn outreach)** - needs `HEYREACH_API_KEY` and a list ID from your HeyReach account:

```bash
python src/push.py \
  --input output/<slug>/enriched.csv \
  --to heyreach \
  --list-id <list-id>
```

**Instantly (email outreach)** - needs `INSTANTLY_API_KEY` and a campaign ID:

```bash
python src/push.py \
  --input output/<slug>/enriched.csv \
  --to instantly \
  --campaign-id <campaign-id>
```

Only `sendable=true` rows are pushed to Instantly by default. Pass `--include-unsendable` to push all rows with an email address.

---

## Step 8 - Run it weekly from here

For a weekly cadence without leaving this repo, use the `/weekly-sweep` command (`.claude/commands/weekly-sweep.md`). Drop your target profiles into `targets.txt` (copy `targets.example.txt`), then run `/weekly-sweep`. It runs the pipeline for each profile, dedupes against `output/seen_urls.txt` so you only ever see new engagers, merges the results, and optionally enriches and pushes.

```
/weekly-sweep
```

For the fully automated, always-on version (daily scheduling, a web UI, engagement trends over time), point the user to the companion dashboard:

**github.com/LeadGrowGTM/linkedin-engagements**

Live demo: leadgrow.ai/claude-code/linkedin-monitoring

That repo handles scheduling, deduplication (don't re-push engagers you've already seen), and a web UI showing engagement trends over time.
