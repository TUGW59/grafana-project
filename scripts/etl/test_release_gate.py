"""Synthetic release decisions exercise the gate without approving project data."""
import json
from pathlib import Path
import tempfile
import unittest

from release_gate import RIGHTS_FILES, validate_distribution
from review_decisions import sha256_bytes


class ScopeGateTests(unittest.TestCase):
    def test_independent_owner_hash_and_all_receipts_are_required(self):
        scope = 'cats_distribution'
        binding = {'manifestSHA256': 'a' * 64, 'ledgerSHA256': 'b' * 64}
        decision = dict(binding, scope=scope, evidenceSHA256={})
        with tempfile.TemporaryDirectory() as temp:
            evidence = Path(temp)
            for category, name in RIGHTS_FILES.items():
                record = dict(binding, schemaVersion=1, category=category, scope=scope,
                              status='APPROVED', reviewer='Synthetic Reviewer',
                              evidenceNote='Synthetic scope-specific proof',
                              checkedAt='2025-01-01T00:00:00Z', blockers=[])
                raw = json.dumps(record).encode()
                (evidence/name).write_bytes(raw)
                decision['evidenceSHA256'][category] = sha256_bytes(raw)
            raw = json.dumps(decision).encode()
            trusted_hash = sha256_bytes(raw)
            self.assertEqual(validate_distribution(decision, raw, scope, evidence, trusted_hash), [])
            self.assertTrue(validate_distribution(decision, raw, scope, evidence, None))
            self.assertTrue(validate_distribution(decision, raw, 'public_distribution', evidence, trusted_hash))
            receipt = evidence / RIGHTS_FILES['privacy']
            receipt.write_bytes(receipt.read_bytes() + b' ')
            self.assertTrue(validate_distribution(decision, raw, scope, evidence, trusted_hash))
