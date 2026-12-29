"""Pinned security-sensitive libraries must stay at or above their CVE-fixed versions."""
import re
from pathlib import Path

import pytest

PIN_FILE = Path(__file__).resolve().parents[1] / "uv.lock"
FLOORS = {
    "pyjwt": "2.14.0",
    "certifi": "2026.10.18",
    "pyasn1": "0.6.5",
    "urllib3": "2.8.0",
    "mcp": "1.30.0",
}


def _version(text):
    return tuple(int(p) for p in re.findall(r"\d+", text))


def _pinned():
    text = PIN_FILE.read_text()
    if PIN_FILE.name == "uv.lock":
        pairs = re.findall(r'^name = "([^"]+)"\nversion = "([^"]+)"', text, re.M)
    else:
        pairs = re.findall(r"^([A-Za-z0-9_.-]+)==([^\s;#]+)", text, re.M)
    found = {}
    for name, ver in pairs:
        found.setdefault(name.lower().replace("_", "-"), []).append(ver)
    return found


@pytest.mark.parametrize("package,floor", sorted(FLOORS.items()))
def test_pinned_version_is_not_below_cve_fix(package, floor):
    versions = _pinned().get(package)
    assert versions, f"{package} is not pinned in {PIN_FILE.name}"
    for ver in versions:
        assert _version(ver) >= _version(floor), f"{package} {ver} < {floor} in {PIN_FILE.name}"
