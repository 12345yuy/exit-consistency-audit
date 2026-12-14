import unittest
from src import layers

class TestLayers(unittest.TestCase):
    def test_timezone_consistent(self):
        r = layers.check_timezone(0, 30)
        self.assertEqual(r["status"], "consistent")

    def test_timezone_inconsistent(self):
        r = layers.check_timezone(0, 200)
        self.assertEqual(r["status"], "inconsistent")

    def test_timezone_unknown(self):
        r = layers.check_timezone(None, 0)
        self.assertEqual(r["status"], "unknown")

    def test_locale_consistent(self):
        region_lang = {"US": ["en-US", "es-US"]}
        r = layers.check_locale("en-GB", "US", region_lang)
        self.assertEqual(r["status"], "consistent")

    def test_locale_inconsistent(self):
        region_lang = {"US": ["en-US"]}
        r = layers.check_locale("fr-FR", "US", region_lang)
        self.assertEqual(r["status"], "inconsistent")

    def test_locale_unknown(self):
        r = layers.check_locale(None, "US", {"US": ["en-US"]})
        self.assertEqual(r["status"], "unknown")

    def test_webrtc_consistent(self):
        r = layers.check_webrtc(["203.0.113.10", ""], "203.0.113.10")
        self.assertEqual(r["status"], "consistent")

    def test_webrtc_inconsistent(self):
        r = layers.check_webrtc(["203.0.113.11"], "203.0.113.10")
        self.assertEqual(r["status"], "inconsistent")

    def test_webrtc_unknown(self):
        r = layers.check_webrtc(None, "203.0.113.10")
        self.assertEqual(r["status"], "unknown")

    def test_dns_consistent_local_same(self):
        r = layers.check_dns("US", "US", True)
        self.assertEqual(r["status"], "consistent")

    def test_dns_consistent_remote(self):
        r = layers.check_dns("EU", "US", False)
        self.assertEqual(r["status"], "consistent")

    def test_dns_inconsistent(self):
        r = layers.check_dns("EU", "US", True)
        self.assertEqual(r["status"], "inconsistent")

    def test_dns_unknown(self):
        r = layers.check_dns(None, "US", True)
        self.assertEqual(r["status"], "unknown")

    def test_version_consistent(self):
        r = layers.check_version(92, 92)
        self.assertEqual(r["status"], "consistent")

    def test_version_inconsistent(self):
        r = layers.check_version(92, 93)
        self.assertEqual(r["status"], "inconsistent")

    def test_version_unknown(self):
        r = layers.check_version(None, 92)
        self.assertEqual(r["status"], "unknown")

if __name__ == "__main__":
    unittest.main()
