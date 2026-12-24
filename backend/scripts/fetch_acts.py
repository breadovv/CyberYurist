"""Download the acts listed in corpus/manifest.yaml as raw HTML (run on the acquisition station).

Usage (from backend/):  py scripts/fetch_acts.py [--force]
Be polite: identify yourself, wait between requests, and check the site's terms first.
"""

import argparse
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
import yaml

CORPUS = Path(__file__).resolve().parents[2] / "corpus"
HEADERS = {
    "User-Agent": "CyberYurist-diploma-research/0.1 (student project; contact: <your email>)"
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-download existing files")
    ap.add_argument("--delay", type=float, default=3.0, help="seconds between requests")
    args = ap.parse_args()

    manifest = yaml.safe_load((CORPUS / "manifest.yaml").read_text(encoding="utf-8"))
    raw = CORPUS / "raw"
    raw.mkdir(exist_ok=True)
    with httpx.Client(headers=HEADERS, timeout=30, follow_redirects=True) as client:
        for act in manifest["acts"]:
            url, act_id = act.get("source_url"), act["id"]
            if not url:
                print(f"SKIP {act_id}: no source_url in manifest")
                continue
            target = raw / f"{act_id}.html"
            if target.exists() and not args.force:
                print(f"SKIP {act_id}: already downloaded")
                continue
            resp = client.get(url)
            body = resp.text
            if resp.status_code != 200 or "law-paragraph" not in body:
                print(f"FAIL {act_id}: HTTP {resp.status_code}, no law text in the response.")
                print("  The page may need JavaScript: save it manually or use a headless browser.")
                continue
            target.write_text(body, encoding="utf-8")
            meta = {
                "url": url,
                "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
                "sha256": hashlib.sha256(resp.content).hexdigest(),
                "bytes": len(resp.content),
            }
            (raw / f"{act_id}.meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
            print(f"OK   {act_id}: {len(resp.content)} bytes")
            time.sleep(args.delay)


if __name__ == "__main__":
    main()
