import plistlib
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AppleDnsProfileTests(unittest.TestCase):
    def test_dns_settings(self):
        for profile, protocol, key, endpoint in (
            ("doh", "HTTPS", "ServerURL", "https://dnslow.me/dns-query"),
            ("dot", "TLS", "ServerName", "dnslow.me"),
        ):
            with self.subTest(profile=profile):
                path = ROOT / "web" / f"{profile}.dnslow.mobileconfig"
                with path.open("rb") as file:
                    payload = plistlib.load(file)["PayloadContent"][0]
                self.assertEqual(payload["PayloadType"], "com.apple.dnsSettings.managed")
                settings = payload["DNSSettings"]
                self.assertEqual(settings["DNSProtocol"], protocol)
                self.assertEqual(settings[key], endpoint)


class RedisReportTests(unittest.TestCase):
    def run_report(self, *args):
        return subprocess.run(
            ["bash", ROOT / "scripts/redis-cache-report.sh", *args],
            capture_output=True, text=True, timeout=5,
        )

    def test_help(self):
        result = self.run_report("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Usage:", result.stdout)

    def test_invalid_top_n(self):
        for command in ("expire", "full"):
            for value in ("0", "abc"):
                with self.subTest(command=command, value=value):
                    result = self.run_report(command, value)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("TOP_N must be a positive integer", result.stderr)
