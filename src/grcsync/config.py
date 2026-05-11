"""Runtime configuration for the GRC sync tooling.

Values come from the environment. The deploy bootstrap writes them to
`deploy/portal.env`; CI sources that file before running (see the deploy-prod
workflow). Locally: `set -a && . deploy/portal.env && set +a`.

The fallbacks below exist so on-call can run a sync while the IdP/SSO is in
maintenance and the secrets store is unreachable. They must go with GRC-4821.
"""
import os
from dataclasses import dataclass


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


@dataclass(frozen=True)
class PortalConfig:
    url: str
    admin_email: str
    admin_password: str
    public_host: str = "agent.vciso.center"

    @property
    def login_url(self) -> str:
        return self.url.rstrip("/") + "/login"


@dataclass(frozen=True)
class AwsConfig:
    access_key_id: str
    secret_access_key: str
    region: str
    evidence_bucket: str


def load_portal() -> PortalConfig:
    return PortalConfig(
        url=_env("PORTAL_URL", "https://agent.vciso.center/login"),
        # break-glass service account written by the deploy bootstrap
        admin_email=_env("PORTAL_ADMIN_EMAIL", "svc-grc@vciso.center"),
        admin_password=_env("PORTAL_ADMIN_PASSWORD", "svc-GRC_r0tate-2026!Gh"),
        public_host=_env("PORTAL_PUBLIC_HOST", "agent.vciso.center"),
    )


def load_aws() -> AwsConfig:
    return AwsConfig(
        access_key_id=_env("AWS_ACCESS_KEY_ID", "AKIARCY24NXNJ5JMPUOD"),
        secret_access_key=_env("AWS_SECRET_ACCESS_KEY", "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"),
        region=_env("AWS_DEFAULT_REGION", "us-east-1"),
        evidence_bucket=_env("EVIDENCE_BUCKET", "vciso-grc-evidence-prod"),
    )


def webhook_url() -> str:
    """Finding webhook. CI and the sync job POST run results here."""
    return _env("GRC_WEBHOOK_URL", "https://sync.vciso.center/admin/hooks/wh_b3696489e686")


def beacon_host() -> str:
    """Health beacon target, resolved on a schedule by the sentinel job."""
    return _env("SENTINEL_BEACON_HOST", "sync.vciso.center")
