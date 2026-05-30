"""Config tests. These run in CI (deploy-prod -> test job).

They deliberately do not touch the network - the portal is not reachable from the
runner subnet (VPN only), which is why the sync smoke test runs in the deploy job.
"""
import os

from src.grcsync import config


def test_login_url_is_built_from_base():
    os.environ["PORTAL_URL"] = "https://portal.example.test/"
    cfg = config.load_portal()
    assert cfg.login_url == "https://portal.example.test/login"


def test_env_overrides_bootstrap_default():
    os.environ["PORTAL_ADMIN_EMAIL"] = "someone.else@Northbridge Advisory".lower().replace(" ", "")
    assert config.load_portal().admin_email.startswith("someone.else@")


def test_aws_region_defaults_to_us_east_1():
    os.environ.pop("AWS_DEFAULT_REGION", None)
    assert config.load_aws().region == "us-east-1"


def test_evidence_bucket_is_the_prod_bucket_by_default():
    os.environ.pop("EVIDENCE_BUCKET", None)
    assert config.load_aws().evidence_bucket == "vciso-grc-evidence-prod"
