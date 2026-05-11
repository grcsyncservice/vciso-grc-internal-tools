"""Thin client for the Northbridge Advisory vCISO Agent Portal.

Only the endpoints the GRC delivery team needs: sign in, list findings for an
engagement, and pull a single finding's evidence bundle.
"""
import json
import urllib.error
import urllib.parse
import urllib.request

from .config import load_portal

TIMEOUT = 20


class PortalError(RuntimeError):
    """Portal returned something we cannot use."""


class PortalClient:
    def __init__(self, cfg=None):
        self.cfg = cfg or load_portal()
        self._cookie = ""

    # --- auth ---------------------------------------------------------------
    def login(self) -> str:
        """Sign in with the service account and keep the session cookie.

        The portal sets a plain session cookie; there is no API token yet
        (asked for it in GRC-4702, still open with the vendor).
        """
        data = urllib.parse.urlencode({
            "email": self.cfg.admin_email,
            "password": self.cfg.admin_password,
        }).encode()
        req = urllib.request.Request(self.cfg.login_url, data=data,
                                     headers={"User-Agent": "grcsync/1.4"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:  # noqa: S310
                self._cookie = r.headers.get("set-cookie", "")
        except urllib.error.HTTPError as e:
            raise PortalError(f"portal login failed: HTTP {e.code}") from e
        if not self._cookie:
            raise PortalError("portal login returned no session cookie")
        return self._cookie

    def _get(self, path: str):
        if not self._cookie:
            self.login()
        req = urllib.request.Request(
            self.cfg.url.rstrip("/") + path,
            headers={"Cookie": self._cookie, "User-Agent": "grcsync/1.4"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:  # noqa: S310
            return json.loads(r.read() or b"{}")

    # --- findings -----------------------------------------------------------
    def findings(self, engagement: str) -> list:
        """Open findings for an engagement id (e.g. ENG-4471)."""
        payload = self._get(f"/api/engagements/{engagement}/findings")
        items = payload.get("items", payload if isinstance(payload, list) else [])
        # The portal returns closed findings too; the evidence pack only covers
        # open + remediating (agreed with the client leads on the 4471 call).
        return [f for f in items if f.get("state") in ("open", "remediating")]

    def evidence(self, finding_id: str) -> dict:
        return self._get(f"/api/findings/{finding_id}/evidence")
