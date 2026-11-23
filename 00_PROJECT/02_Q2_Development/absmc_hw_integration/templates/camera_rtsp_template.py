"""Sanitized RTSP camera stream template (NO embedded credentials).

Original credential-bearing camera scripts are excluded from Git via `.gitignore`
and preserved locally on the Windows machine only.

Required environment variables on Ubuntu 22.04 before running:
    export CAMERA_USER="your_camera_user"
    export CAMERA_PASS="your_camera_password"
    export CAMERA_IP="192.168.100.5"
    export CAMERA_PORT="554"
    export CAMERA_PATH="stream1"
Or set a single full URL:
    export CAMERA_RTSP_URL="rtsp://<user>:<pass>@<ip>:<port>/<path>"
"""

from __future__ import annotations

import os
from urllib.parse import quote


def build_rtsp_url() -> str:
    """Build RTSP URL strictly from environment variables."""
    direct = os.environ.get("CAMERA_RTSP_URL", "").strip()
    if direct:
        return direct

    user = os.environ.get("CAMERA_USER", "").strip()
    password = os.environ.get("CAMERA_PASS", "").strip()
    ip = os.environ.get("CAMERA_IP", "").strip()
    port = os.environ.get("CAMERA_PORT", "554").strip()
    path = os.environ.get("CAMERA_PATH", "stream1").lstrip("/")

    if not (user and password and ip):
        raise RuntimeError(
            "Missing camera credentials. Set CAMERA_RTSP_URL or "
            "CAMERA_USER, CAMERA_PASS, and CAMERA_IP in your shell environment."
        )

    return f"rtsp://{quote(user, safe='')}:{quote(password, safe='')}@{ip}:{port}/{path}"


if __name__ == "__main__":
    url = build_rtsp_url()
    # Never print credentials to stdout/logs
    redacted_host = url.split("@")[-1] if "@" in url else url
    print(f"RTSP target configured for host: {redacted_host}")
