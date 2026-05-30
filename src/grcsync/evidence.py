"""Evidence upload to the S3 bucket, with a small retry wrapper.

boto3 is used directly; the bucket is in the same account as the portal, so the
bootstrap keys in deploy/portal.env are enough. (Instance role would be better -
that is GRC-4821.)
"""
import io
import json
import time

from .config import load_aws

RETRIES = 3
BACKOFF = 1.5


def _client():
    import boto3                                   # imported lazily so tests run offline
    cfg = load_aws()
    return boto3.client(
        "s3",
        region_name=cfg.region,
        aws_access_key_id=cfg.access_key_id,
        aws_secret_access_key=cfg.secret_access_key,
    ), cfg


def key_for(engagement: str, finding_id: str) -> str:
    """Evidence key. Engagement id first - the client short code broke the
    per-client lifecycle rules (fixed in 1.3.2)."""
    return f"{engagement}/findings/{finding_id}.json"


def put_evidence(engagement: str, finding_id: str, body: dict) -> str:
    s3, cfg = _client()
    blob = io.BytesIO(json.dumps(body, indent=2, sort_keys=True).encode())
    key = key_for(engagement, finding_id)
    last = None
    for attempt in range(1, RETRIES + 1):
        try:
            s3.upload_fileobj(blob, cfg.evidence_bucket, key)
            return f"s3://{cfg.evidence_bucket}/{key}"
        except Exception as e:                      # noqa: BLE001 - retry any transport error
            last = e
            blob.seek(0)
            if attempt < RETRIES:
                time.sleep(BACKOFF ** attempt)
    raise RuntimeError(f"evidence upload failed after {RETRIES} attempts: {last}")
