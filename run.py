"""Orchestrator: harvest -> (enrich) -> icp -> rank

Usage:
  python run.py --profile <linkedin-url> --slug <slug> --domain <domain> [options]
  python run.py --profile <linkedin-url> --slug <slug> --icp icp.yaml [options]
"""
import argparse
import subprocess
import sys
from pathlib import Path


def run_step(label: str, cmd: list[str]) -> None:
    print(f"\n{'='*60}")
    print(f"STEP: {label}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        sys.exit(f"Step failed: {label} (exit {result.returncode})")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Full pipeline: harvest LinkedIn engagers, derive ICP, rank as warm buyers"
    )
    ap.add_argument("--profile", required=True, help="LinkedIn profile URL to harvest")
    ap.add_argument("--slug", required=True, help="Short identifier for this run (output folder name)")
    ap.add_argument("--output-dir", default="./output", help="Base output directory")

    icp_mode = ap.add_mutually_exclusive_group(required=True)
    icp_mode.add_argument("--domain", help="Auto ICP: scrape this domain and infer ICP via LLM")
    icp_mode.add_argument("--icp", metavar="PATH", help="Manual ICP: path to your icp.yaml")

    ap.add_argument("--enrich", action="store_true",
                    help="Optional: enrich top engager companies (costs extra Apify credits)")
    ap.add_argument("--max-posts", type=int, default=0)
    ap.add_argument("--max-reactions", type=int, default=100)
    ap.add_argument("--max-comments", type=int, default=50)
    ap.add_argument("--posted-limit", default="month")
    args = ap.parse_args()

    py = sys.executable
    out = args.output_dir
    slug = args.slug

    # Step 1: Harvest
    harvest_cmd = [
        py, "src/harvest.py",
        "--profile", args.profile,
        "--slug", slug,
        "--max-posts", str(args.max_posts),
        "--max-reactions", str(args.max_reactions),
        "--max-comments", str(args.max_comments),
        "--posted-limit", args.posted_limit,
        "--output-dir", out,
    ]
    run_step("Harvest posts + engagers", harvest_cmd)

    # Step 2 (optional): Enrich companies
    if args.enrich:
        enrich_cmd = [
            py, "src/enrich.py",
            "--slug", slug,
            "--from-engagers",
            "--output-dir", out,
        ]
        run_step("Enrich engager companies", enrich_cmd)

    # Step 3: ICP
    icp_cmd = [
        py, "src/icp.py",
        "--slug", slug,
        "--output-dir", out,
    ]
    if args.domain:
        icp_cmd += ["--domain", args.domain]
    else:
        icp_cmd += ["--icp", args.icp]
    run_step("Derive/load ICP", icp_cmd)

    # Step 4: Rank
    rank_cmd = [
        py, "src/rank.py",
        "--slug", slug,
        "--output-dir", out,
    ]
    run_step("Score + rank engagers", rank_cmd)

    out_csv = Path(out) / slug / "ranked_engagers.csv"
    print(f"\n{'='*60}")
    print("PIPELINE COMPLETE")
    print(f"  Slug       : {slug}")
    print(f"  Ranked CSV : {out_csv.resolve()}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
