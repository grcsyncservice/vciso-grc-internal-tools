#!/usr/bin/env python3
"""Sync GRC findings from the Northbridge Advisory vCISO Agent Portal to the evidence bucket.

Runs in CI (deploy-prod) and locally. Reads config from the environment
(see deploy/portal.env). The package fallbacks in src/grcsync/config.py hold the
bootstrap service-account values so on-call can run this during an IdP/SSO
maintenance window; they move to the secrets store under GRC-4821.

    pip install -r requirements.txt
    set -a && . deploy/portal.env && set +a
    python scripts/sync_findings.py --once --engagement ENG-4471
"""
import argparse
import sys
import time

from src.grcsync import config
from src.grcsync.client import PortalClient, PortalError
from src.grcsync.evidence import put_evidence

DEFAULT_ENGAGEMENT = "ENG-4471"
POLL_SECONDS = 900


def _run_once(engagement: str) -> int:
    portal = config.load_portal()
    aws = config.load_aws()
    print(f"[sync] portal={portal.url} admin={portal.admin_email} "
          f"bucket={aws.evidence_bucket} engagement={engagement}")
    client = PortalClient(portal)
    client.login()
    findings = client.findings(engagement)
    print(f"[sync] {len(findings)} open/remediating finding(s)")
    for f in findings:
        fid = f.get("id") or f.get("finding_id")
        if not fid:
            continue
        pack = client.evidence(fid)
        where = put_evidence(engagement, fid, pack)
        print(f"[sync]   {fid} -> {where}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync GRC findings to the evidence bucket.")
    ap.add_argument("--once", action="store_true", help="one sync pass then exit")
    ap.add_argument("--engagement", default=DEFAULT_ENGAGEMENT, help="engagement id")
    args = ap.parse_args()
    try:
        if args.once:
            return _run_once(args.engagement)
        while True:                                 # deployed as a long-running job
            _run_once(args.engagement)
            time.sleep(POLL_SECONDS)
    except PortalError as e:
        print(f"[sync] ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
