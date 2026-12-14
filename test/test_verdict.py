import unittest, json, os, subprocess, sys, tempfile
from src import verdict, layers

class TestVerdict(unittest.TestCase):
    def test_aggregate_all_consistent(self):
        results = [
            {"layer":"a","status":"consistent"},
            {"layer":"b","status":"consistent"},
        ]
        agg = verdict.aggregate(results)
        self.assertEqual(agg["verdict"], "consistent")
        self.assertEqual(agg["counts"]["consistent"], 2)

    def test_aggregate_inconsistent_precedence(self):
        results = [
            {"layer":"a","status":"consistent"},
            {"layer":"b","status":"inconsistent"},
            {"layer":"c","status":"unknown"},
        ]
        agg = verdict.aggregate(results)
        self.assertEqual(agg["verdict"], "inconsistent")
        self.assertIn("b", agg["inconsistent_layers"])

    def test_aggregate_inconclusive_when_unknown(self):
        results = [
            {"layer":"a","status":"consistent"},
            {"layer":"c","status":"unknown"},
        ]
        agg = verdict.aggregate(results)
        self.assertEqual(agg["verdict"], "inconclusive")
        self.assertIn("c", agg["unknown_layers"])

    def test_aggregate_empty(self):
        agg = verdict.aggregate([])
        self.assertEqual(agg["verdict"], "inconclusive")

    def test_run_audit_consistent(self):
        obs = {
            "declared_offset_min":0,"exit_offset_min":30,
            "declared_language":"en-GB","exit_region":"US",
            "region_languages":{"US":["en-US"]},
            "webrtc_addresses":["203.0.113.10"],"exit_address":"203.0.113.10",
            "dns_resolver_region":"US","dns_resolver_is_local":True,
            "claimed_major":92,"observed_major":92
        }
        res = verdict.run_audit(obs)
        self.assertEqual(res["verdict"], "consistent")

    def test_run_audit_inconsistent(self):
        obs = {
            "declared_offset_min":0,"exit_offset_min":200,
            "declared_language":"en-GB","exit_region":"US",
            "region_languages":{"US":["en-US"]},
            "webrtc_addresses":["203.0.113.11"],"exit_address":"203.0.113.10",
            "dns_resolver_region":"EU","dns_resolver_is_local":True,
            "claimed_major":92,"observed_major":93
        }
        res = verdict.run_audit(obs)
        self.assertEqual(res["verdict"], "inconsistent")

    def test_run_audit_inconclusive(self):
        obs = {"declared_offset_min":0}
        res = verdict.run_audit(obs)
        self.assertEqual(res["verdict"], "inconclusive")

    def test_cli_exit_codes(self):
        obs = {
            "declared_offset_min":0,"exit_offset_min":30,
            "declared_language":"en-GB","exit_region":"US",
            "region_languages":{"US":["en-US"]},
            "webrtc_addresses":["203.0.113.10"],"exit_address":"203.0.113.10",
            "dns_resolver_region":"US","dns_resolver_is_local":True,
            "claimed_major":92,"observed_major":92
        }
        with tempfile.NamedTemporaryFile("w+", delete=False) as tf:
            json.dump(obs, tf)
            tf.flush()
            path = tf.name
        try:
            proc = subprocess.run([sys.executable, "-m", "src.cli", path],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(proc.returncode, 0)
            out = json.loads(proc.stdout)
            self.assertEqual(out["verdict"], "consistent")
        finally:
            os.unlink(path)

if __name__ == "__main__":
    unittest.main()
