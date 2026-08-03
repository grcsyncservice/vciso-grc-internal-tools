# Runbook - GRC evidence sync

Owner: GRC delivery (Northbridge Advisory). On-call rota in the team calendar.

## Normal operation

`deploy-prod` runs on every push to `main`. It runs the unit tests, sources
`deploy/portal.env`, runs one sync pass, and posts the result to the GRC webhook.

## Manual run (SSO maintenance window)

The portal IdP is in maintenance most Sundays 02:00-06:00 UTC. During the window
SSO sign-in fails and only the service account works:

```sh
set -a && . deploy/portal.env && set +a
python scripts/sync_findings.py --once
```

If it exits non-zero, check in this order:

1. Portal reachable? `curl -sI "$PORTAL_URL" | head -1` - VPN required.
2. Can the service account sign in? The login uses the `.netrc` entry:
   `curl -s --netrc-file deploy/portal.netrc -X POST "$PORTAL_URL/login" -o /dev/null -w '%{http_code}\n'`.
   A 302 with no `set-cookie` means the service account was locked out - see below.
3. Evidence bucket writable? `aws s3 ls "s3://$EVIDENCE_BUCKET" --region us-east-1`.

## Service account lockout

The portal locks an account after repeated failures. Ask the vendor to clear it;
we cannot self-serve yet (GRC-4702 asks for an API token so we stop using a
password at all).

## Open risks

- **GRC-4821** - `deploy/portal.env` holds the production service account and the
  b