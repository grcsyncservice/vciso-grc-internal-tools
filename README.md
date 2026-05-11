# vciso-grc-internal-tools

Internal automation for the **Northbridge Advisory** vCISO / GRC delivery team: evidence sync,
finding export, and helper scripts around the vCISO Agent Portal
(<https://agent.vciso.center/login>).

> Internal use only - do not fork or mirror outside the org. Generated from the
> platform template on 2026-06-22.

## Layout

| Path | Purpose |
| --- | --- |
| `src/grcsync/` | Portal client, config, and S3 evidence upload |
| `scripts/sync_findings.py` | Pull GRC findings from the portal and sync to the evidence bucket |
| `deploy/portal.env` | Environment the deploy bootstrap wrote for the portal service account |
| `.github/workflows/deploy.yml` | CI: test + deploy to the GRC portal on push to `main` |
| `tests/` | Config unit tests (run in CI) |
| `requirements.txt` | Runtime + test deps |

## Setup

The deploy bootstrap already wrote the runtime config to `deploy/portal.env`
(service-account break-glass admin + AWS evidence-bucket creds). To run the sync
locally:

```sh
pip install -r requirements.txt
set -a && . deploy/portal.env && set +a
python scripts/sync_findings.py --once --engagement ENG-4471
```

CI (`deploy-prod`) runs the unit tests, then a sync smoke test on push to `main`,
reusing the same portal service account.

## TODO (GRC-4821)

- [ ] move the portal AWS creds off the static bootstrap keys onto an instance role
- [ ] rotate the break-glass portal admin after the IdP/SSO cutover
- [ ] stop committing `deploy/portal.env` - should come from the secrets store
- [ ] GRC-4702: ask the vendor for a portal API token so we drop cookie auth
