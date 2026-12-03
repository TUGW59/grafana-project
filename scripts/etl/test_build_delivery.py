"""Synthetic fixture proves scope validation before packaging any observations."""
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
import tempfile

from build_delivery import RUNTIME_CHECKS, read_release
from release_gate import RIGHTS_FILES
from review_decisions import package_binding, sha256_bytes
from test_review_decisions import accepted_ledger, candidate


class DeliveryTests(TestCase):
    def test_scope_receipts_source_commit_and_attribution(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            dataset = folder/'synthetic'
            dataset.mkdir()
            candidate(dataset)
            binding = package_binding(dataset)
            ledger = folder/'review.json'
            ledger.write_text(json.dumps(accepted_ledger(binding)))
            commit = 'a'*40
            scope = 'cats_distribution'
            pins = dict(manifestSHA256=binding['manifestSHA256'], ledgerSHA256=sha256_bytes(ledger.read_bytes()))
            hashes = {}
            for kind, filename in RIGHTS_FILES.items():
                receipt = dict(pins, schemaVersion=1, category=kind, scope=scope, status='APPROVED',
                               reviewer='Synthetic owner', evidenceNote='Synthetic fixture',
                               blockers=[], checkedAt='2025-01-01T00:00:00Z')
                raw = json.dumps(receipt).encode()
                (folder/filename).write_bytes(raw)
                hashes[kind] = sha256_bytes(raw)
            decision = folder/'owner.json'
            runtime = dict(scope=scope, sourceCommit=commit, manifestSHA256=binding['manifestSHA256'],
                           reviewer='Synthetic reviewer', evidenceNote='Synthetic acceptance fixture',
                           checkedAt='2025-01-01T00:00:00Z', checks=dict.fromkeys(RUNTIME_CHECKS, 'PASS'))
            runtime_path = folder/'runtime-acceptance.json'
            runtime_path.write_text(json.dumps(runtime))
            decision.write_text(json.dumps(dict(pins, schemaVersion=1, scope=scope, status='APPROVED',
                owner='Synthetic owner', approvedAt='2025-01-01T00:00:00Z', blockers=[],
                sourceCommit=commit, evidenceSHA256=hashes, packageVersion=binding['packageVersion'],
                snapshotVersion=binding['snapshotVersion'], payloadSHA256=binding['payloadSHA256'],
                runtimeSHA256=sha256_bytes(runtime_path.read_bytes()))))
            args = SimpleNamespace(dataset=dataset, ledger=ledger, decision=decision, evidence_dir=folder,
                                   trusted_decision_sha256=sha256_bytes(decision.read_bytes()), scope=scope)
            data, proof = read_release(args, commit)
            self.assertEqual(proof['scope'], scope)
            self.assertEqual(len(data), 5)
            self.assertIn(b'https://example.org/story', data['ATTRIBUTION.csv'])
            with self.assertRaisesRegex(ValueError, 'source commit'):
                read_release(args, 'b'*40)
            args.scope = 'public_distribution'
            with self.assertRaisesRegex(ValueError, 'scope mismatch'):
                read_release(args, commit)
            args.scope = scope
            runtime_path.write_text(json.dumps(dict(runtime, evidenceNote='Changed evidence')))
            with self.assertRaisesRegex(ValueError, 'Runtime acceptance'):
                read_release(args, commit)
