"""Validate a scope-specific release decision without modifying or distributing data."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
from review_decisions import package_binding, validate_ledger, meaningful, is_iso_timestamp, private_json

SCOPES = {'local_review', 'cats_distribution', 'public_distribution'}
RIGHTS_FILES = {
    'story_oracle': 'story-oracle-rights.json',
    'providers': 'provider-terms.json',
    'privacy': 'privacy-review.json',
    'attribution': 'attribution-review.json',
}
BINDING_KEYS = ('packageVersion', 'snapshotVersion', 'manifestSHA256', 'payloadSHA256')
SHA256_PATTERN = re.compile(r'[a-f0-9]{64}')


def validate_decision(decision, binding, ledger_bytes, ledger_result, expected_scope):
    errors = []
    if not isinstance(decision, dict):
        return ['decision must be an object']
    if type(decision.get('schemaVersion')) is not int or decision['schemaVersion'] != 1:
        errors.append('unsupported decision schema')
    if expected_scope not in SCOPES or decision.get('scope') != expected_scope:
        errors.append('scope mismatch')
    if expected_scope != 'local_review' and not isinstance(decision.get('evidenceSHA256'), dict):
        errors.append('distribution HOLD: missing rights evidence hashes')
    if decision.get('status') != 'APPROVED':
        errors.append('decision status is not APPROVED')
    if not meaningful(decision.get('owner')):
        errors.append('missing or placeholder owner')
    if not is_iso_timestamp(decision.get('approvedAt')):
        errors.append('invalid approvedAt')
    for key in BINDING_KEYS:
        if decision.get(key) != binding[key]:
            label = 'payload hash' if key == 'payloadSHA256' else key
            errors.append(label + ' mismatch')
    if decision.get('ledgerSHA256') != hashlib.sha256(ledger_bytes).hexdigest():
        errors.append('ledger hash mismatch')
    if decision.get('blockers') != []:
        errors.append('decision must explicitly have no blockers')
    if not ledger_result['valid']:
        errors.append('ledger is invalid')
    summary = ledger_result['summary']
    required = summary.get('required', 0)
    if not required or summary.get('byDecision', {}).get('ACCEPT', 0) != required:
        errors.append('ledger has unresolved decisions')
    return errors


def validate_distribution(decision, raw, scope, evidence_dir, trusted_hash):
    if not isinstance(decision, dict):
        return ['distribution HOLD: invalid decision']
    if (not isinstance(trusted_hash, str) or not SHA256_PATTERN.fullmatch(trusted_hash)
            or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), trusted_hash)):
        return ['distribution HOLD: owner decision hash must match an independently verified value']
    evidence_hashes = decision.get('evidenceSHA256')
    if evidence_dir is None or not isinstance(evidence_hashes, dict) or evidence_hashes.keys() != RIGHTS_FILES.keys():
        return ['distribution HOLD: complete scope-bound rights evidence is required']
    errors = []
    for category, name in RIGHTS_FILES.items():
        expected = evidence_hashes[category]
        try:
            file = evidence_dir / name
            if file.is_symlink() or not file.is_file() or file.stat().st_size > 2_000_000:
                raise ValueError()
            content = file.read_bytes()
            if not isinstance(expected, str) or not SHA256_PATTERN.fullmatch(expected) or hashlib.sha256(content).hexdigest() != expected:
                raise ValueError()
            receipt = json.loads(content)
            if (not isinstance(receipt, dict) or type(receipt.get('schemaVersion')) is not int or receipt['schemaVersion'] != 1
                    or receipt.get('category') != category or receipt.get('scope') != scope
                    or receipt.get('manifestSHA256') != decision.get('manifestSHA256')
                    or receipt.get('ledgerSHA256') != decision.get('ledgerSHA256')
                    or receipt.get('status') != 'APPROVED' or not meaningful(receipt.get('reviewer'))
                    or not meaningful(receipt.get('evidenceNote')) or not is_iso_timestamp(receipt.get('checkedAt'))
                    or receipt.get('blockers') != []):
                raise ValueError()
        except (OSError, ValueError, TypeError):
            errors.append('distribution HOLD: missing or invalid ' + category + ' receipt')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('dataset', 'ledger', 'report'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--decision', type=Path)
    parser.add_argument('--scope', choices=sorted(SCOPES), required=True)
    parser.add_argument('--evidence-dir', type=Path)
    parser.add_argument('--trusted-decision-sha256')
    args = parser.parse_args()
    if args.dataset.resolve() in args.report.resolve().parents:
        parser.error('write the gate report outside the dataset')
    binding = package_binding(args.dataset)
    ledger = args.ledger.read_bytes()
    result = validate_ledger(json.loads(ledger), binding)
    raw = args.decision.read_bytes() if args.decision else b''
    decision = json.loads(raw) if args.decision else None
    errors = validate_decision(decision, binding, ledger, result, args.scope)
    if args.scope != 'local_review':
        errors.extend(validate_distribution(decision, raw, args.scope, args.evidence_dir, args.trusted_decision_sha256))
    approved = not errors and args.scope != 'local_review'
    status = 'HOLD' if errors else 'SCOPE_APPROVAL_VERIFIED' if approved else 'LOCAL_REVIEW_STRUCTURE_PASS'
    private_json(args.report, {
        'status': status,
        'scope': args.scope,
        'distributionApproved': approved,
        'publicationApproved': approved and args.scope == 'public_distribution',
        'packageVersion': binding['packageVersion'],
        'manifestSHA256': binding['manifestSHA256'],
        'ledgerSHA256': hashlib.sha256(ledger).hexdigest(),
        'decisionSHA256': hashlib.sha256(raw).hexdigest() if args.decision else None,
        'errors': errors,
        'ledger': result['summary'],
    })
    if errors:
        raise SystemExit('HOLD: ' + '; '.join(errors))


if __name__ == '__main__':
    main()
