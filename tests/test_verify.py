import copy
import json
from pathlib import Path
import tempfile
import unittest
from core.verify import TRUSTED, verify


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.file = self.root / "campaigns/demo/submissions/counterexample-001.json"
        self.file.parent.mkdir(parents=True)
        self.data = json.loads((TRUSTED / "campaigns/demo/submissions/counterexample-001.json").read_text())

    def run_candidate(self, data):
        self.file.write_text(json.dumps(data))
        return verify(self.root, "demo", self.file)

    def test_true_counterexample(self):
        r = self.run_candidate(self.data)
        self.assertTrue(r["verified_counterexample"])
        self.assertEqual((r["greedy"], r["optimal"]), (160, 220))

    def test_no_contradiction(self):
        self.data["capacity"] = 60
        self.assertFalse(self.run_candidate(self.data)["verified_counterexample"])

    def test_reject_fabricated_metric(self):
        self.data["optimal"] = 99999
        with self.assertRaises(ValueError): self.run_candidate(self.data)

    def test_reject_out_of_scope(self):
        self.data["capacity"] = 101
        with self.assertRaises(ValueError): self.run_candidate(self.data)

    def test_reject_unknown_claim(self):
        self.data["claim_id"] = "made-up"
        with self.assertRaises(ValueError): self.run_candidate(self.data)

    def test_ignore_candidate_contract(self):
        p = self.root / "campaigns/demo/claims/greedy-knapsack.json"
        p.parent.mkdir()
        p.write_text('{"status":"changed"}')
        self.assertTrue(self.run_candidate(self.data)["verified_counterexample"])

    def test_symlink(self):
        elsewhere = self.root / "other.json"
        elsewhere.write_text(json.dumps(self.data))
        self.file.symlink_to(elsewhere)
        with self.assertRaises(ValueError): verify(self.root, "demo", self.file)

    def test_duplicate_key(self):
        self.file.write_text('{"claim_id":"a","claim_id":"b"}')
        with self.assertRaises(ValueError): verify(self.root, "demo", self.file)
