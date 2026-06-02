# linkedin-warm-leads

Point this at any LinkedIn profile. Get a ranked CSV of warm buyers who already raised their hand.

**The play:** your competitor's founder posts content. Their buyers engage. You harvest every liker and commenter, score them against your ICP, and get a prioritized list of people who are already in the market - before you've sent a single message.

---

## How it works

1. **Harvest** - pull posts + everyone who liked or commented via Apify (`harvestapi/linkedin-profile-posts`)
2. **ICP** - load your ICP from `icp.yaml` (or auto-derive one from your website via Firecrawl + OpenAI)
3. **Rank** - score every engager against the ICP using `gpt-4.1-mini`; output includes `icp_fit` (1-5), `intent` (high/medium/low), and a `rank_score`
4. **Enrich + Push** - find emails via LeadMagic and push to HeyReach (LinkedIn) or Instantly (email)

Output: `output/<slug>/ranked_engagers.csv`

---

## Prerequisites

- Python 3.11+
- [Apify](https://apify.com) account (free tier works; costs ~$0.00175/item)
- OpenAI API key

**Optional (for email + outreach):**
- [Firecrawl](https://firecrawl.dev) - auto-derive ICP from your website
- [LeadMagic](https://leadmagic.io) - find + verify work emails
- [HeyReach](https://heyreach.io) - push to LinkedIn sequence
- [Instantly](https://instantly.ai) - push to email sequence

---

## Apify setup

The harvest step runs the `harvestapi/linkedin-profile-posts` actor on Apify. You need a token.

**Install the Apify CLI and log in:**

```bash
npm install -g apify-cli
apify login
```

Or skip the CLI entirely - just grab your API token from [console.apify.com/account/integrations](https://console.apify.com/account/integrations) and paste it in `.env`.

---

## Quickstart

```bash
git clone https://github.com/LeadGrowGTM/linkedin-warm-leads
cd linkedin-warm-leads
pip install -r requirements.txt
cp .env.example .env   # add your keys
```

**Build your ICP interactively:**

```bash
python setup_icp.py
```

Asks 8 questions (titles, industries, company size, geos, triggers). If `OPENAI_API_KEY` is set, it polishes your answers with `gpt-4.1-mini` before writing `icp.yaml`.

**Run the full pipeline:**

```bash
python run.py --profile https://www.linkedin.com/in/<target> --slug myrun --icp icp.yaml
```

Or auto-derive the ICP from your website (requires `FIRECRAWL_API_KEY`):

```bash
python run.py --profile https://www.linkedin.com/in/<target> --slug myrun --domain yourdomain.com
```

**Available flags:**

| Flag | Default | Description |
|------|---------|-------------|
| `--profile` | required | LinkedIn profile URL to harvest |
| `--slug` | required | Short name for this run (becomes the output folder) |
| `--icp` | - | Path to your `icp.yaml` (mutually exclusive with `--domain`) |
| `--domain` | - | Your domain; auto-derive ICP via Firecrawl + OpenAI |
| `--output-dir` | `./output` | Base output directory |
| `--enrich` | off | Also enrich engager companies (extra Apify credits) |
| `--max-posts` | 0 (all) | Cap number of posts to scrape |
| `--max-reactions` | 100 | Max reactions per post |
| `--max-comments` | 50 | Max comments per post |
| `--posted-limit` | `month` | Time window: `24h`, `week`, or `month` |

Output lands at `output/myrun/ranked_engagers.csv`.

---

## Email enrichment

```bash
python src/email_enrich.py \
  --input output/myrun/ranked_engagers.csv \
  --output output/myrun/enriched.csv
```

Requires `LEADMAGIC_API_KEY`. Adds `email`, `email_status`, `sendable`, and `email_provider` columns. Only rows where `sendable=true` have verified deliverable addresses.

---

## Push to sequencer

**HeyReach (LinkedIn outreach):**

```bash
python src/push.py \
  --input output/myrun/enriched.csv \
  --to heyreach \
  --list-id <your-heyreach-list-id>
```

**Instantly (email outreach):**

```bash
python src/push.py \
  --input output/myrun/enriched.csv \
  --to instantly \
  --campaign-id <your-instantly-campaign-id>
```

Instantly only pushes rows where `sendable=true`. Pass `--include-unsendable` to override.

---

## Cost expectations

| Step | Cost |
|------|------|
| Harvest (posts + engagers) | ~$0.00175/item. 8 posts x 200 engagers = ~$2-4 per run |
| Company enrich (`--enrich`) | Additional per-item cost; measure on first run |
| Ranking (OpenAI gpt-4.1-mini) | ~$0.40/M input tokens + $1.60/M output. Negligible per run |
| Email find (LeadMagic) | Per-credit; check your LeadMagic plan |

A typical run targeting a mid-size founder's last month of posts: **$2-5 total**.

---

## Troubleshooting

**No engagers found** - the actor ran but returned 0 reactions/comments. The profile may have privacy settings that block reaction scraping. Try a different target, or check the raw dataset in your Apify console.

**Rate limit / TIMED-OUT** - Apify actor timed out. Reduce `--max-reactions` and `--max-comments`, or target a smaller post window with `--posted-limit week`.

**Missing key errors** - every required key is validated at runtime with a clear message. Check your `.env` file. Keys needed per step: `APIFY_TOKEN` (harvest), `OPENAI_API_KEY` (ICP + rank), `FIRECRAWL_API_KEY` (--domain mode only), `LEADMAGIC_API_KEY` (email_enrich), `HEYREACH_API_KEY` / `INSTANTLY_API_KEY` (push).

**`recipient_icp.json` not found** - run with `--icp` or `--domain`; the ICP step writes this file before rank runs.

---

## Run it weekly (Claude Code)

Two ways to operate the same engine:

- **Human-led** — load up your competitor and influencer profiles and chain the steps yourself (Quickstart above). Full control, run it whenever.
- **Claude Code, weekly** — drop your target profiles into `targets.txt` (copy `targets.example.txt`), then run `/weekly-sweep` in Claude Code. It runs the pipeline for each profile, dedupes against `output/seen_urls.txt` so you only see new engagers, merges the results, and optionally enriches and pushes. Run it every Monday.

```
/weekly-sweep
```

The command lives at [`.claude/commands/weekly-sweep.md`](.claude/commands/weekly-sweep.md).

## No-code follower export (followingg.co)

Don't want to touch the terminal? [followingg.co](https://followingg.co) exports the full follower list for any LinkedIn profile. Pull a competitor's followers, then feed the CSV into the ICP scoring here to rank by fit. Audience breadth instead of post-specific engagement.

## Scheduled monitoring

For round-the-clock monitoring (run on a cron, auto-push new engagers to your sequencer), see the companion dashboard:

**[github.com/LeadGrowGTM/linkedin-engagements](https://github.com/LeadGrowGTM/linkedin-engagements)**

Live demo: [leadgrow.ai/claude-code/linkedin-monitoring](https://leadgrow.ai/claude-code/linkedin-monitoring)

---

Want this run for you every week? [leadgrow.ai](https://leadgrow.ai)
