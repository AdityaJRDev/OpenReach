"""Check the reviewed Windows lock without installing or contacting PyPI."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "apps/api"
LOCK = API / "requirements-win-py314.lock"


def parse_lock(text):
    pins = {}
    for line in text.splitlines():
        match = re.fullmatch(
            r"([a-z0-9]+(?:-[a-z0-9]+)*)==(\d+(?:\.\d+)+) --hash=sha256:[0-9a-f]{64}",
            line,
        )
        if not match or match[1] in pins:
            raise ValueError("Expected one canonical pin and wheel hash per package")
        pins[match[1]] = match[2]
    return pins


class PythonLockTests(unittest.TestCase):
    def test_direct_and_transitive_versions_match_review(self):
        direct = {}
        for filename in ("requirements.in", "requirements-dev.in"):
            for line in (API / filename).read_text(encoding="utf-8").splitlines():
                if line and not line.startswith("#") and line != "-r requirements.in":
                    name, version = line.split("==")
                    direct[name.lower()] = version
        review = (ROOT / "docs/M1_DEPENDENCIES.md").read_text(encoding="utf-8")
        table = review.split("<!-- python-transitive -->", 1)[1].split("```text", 1)[1].split("```", 1)[0]
        transitive = {
            name.lower(): version
            for name, version in re.findall(r"([\w-]+) (\d+(?:\.\d+)+)", table)
        }
        self.assertEqual((len(direct), len(transitive)), (7, 20))
        self.assertEqual(parse_lock(LOCK.read_text(encoding="ascii")), direct | transitive)

    def test_reject_unhashed_duplicate_and_external_inputs(self):
        pin = "fastapi==0.168.3 --hash=sha256:" + "a" * 64
        for bad in ("fastapi==0.168.3", pin[:-1], pin + "\n" + pin,
                    "--extra-index-url https://example.invalid", "-r requirements.in",
                    pin.replace("==", ">="), pin.replace("sha256", "md5")):
            with self.subTest(line=bad), self.assertRaises(ValueError):
                parse_lock(bad)
