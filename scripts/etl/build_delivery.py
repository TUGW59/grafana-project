"""Create a private source bundle, optionally including data verified for one scope."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from audit_dataset import FILES
from release_gate import validate_decision, validate_distribution
from review_decisions import is_iso_timestamp, meaningful, package_binding, record_details, safe_csv_cell, validate_ledger

SOURCE_PATHS = ('.github', '.gitignore', 'README.md', 'api', 'dashboards', 'data/fixtures',
                'deploy', 'docker-compose.yaml', 'docs', 'packages', 'plugins', 'provisioning', 'scripts')
DATA_SCOPES = ('cats_distribution', 'public_distribution')
RUNTIME_CHECKS = {'cleanInstall', 'world', 'story', 'customDatasource', 'infinity', 'replay'}


def verify_runtime(path, decision, binding, commit, scope):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_000_000:
        raise ValueError('Missing or invalid runtime acceptance')
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    report = json.loads(content)
    if (digest != decision.get('runtimeSHA256') or not isinstance(report, dict)
            or report.get('scope') != scope or report.get('sourceCommit') != commit
            or report.get('manifestSHA256') != binding['manifestSHA256']
            or not is_iso_timestamp(report.get('checkedAt')) or not meaningful(report.get('reviewer'))
            or not meaningful(report.get('evidenceNote'))
            or report.get('checks') != dict.fromkeys(RUNTIME_CHECKS, 'PASS')):
        raise ValueError('Runtime acceptance must match the scope, source and package')
    return digest


def read_release(args, commit):
    if not all((args.dataset, args.ledger, args.decision, args.evidence_dir, args.trusted_decision_sha256)):
        raise ValueError('Distribution needs a package, complete ledger, trusted decision and rights receipts')
    binding = package_binding(args.dataset)
    ledger_bytes = args.ledger.read_bytes()
    ledger = json.loads(ledger_bytes)
    result = validate_ledger(ledger, binding)
    decision_bytes = args.decision.read_bytes()
    decision = json.loads(decision_bytes)
    errors = validate_decision(decision, binding, ledger_bytes, result, args.scope)
    errors.extend(validate_distribution(decision, decision_bytes, args.scope, args.evidence_dir,
                                        args.trusted_decision_sha256))
    if not isinstance(decision, dict) or decision.get('sourceCommit') != commit:
        errors.append('Owner approval must bind this source commit')
    if errors:
        raise ValueError('HOLD: ' + '; '.join(errors))
    runtime_hash = verify_runtime(args.evidence_dir/'runtime-acceptance.json', decision, binding, commit, args.scope)
    expected = {'manifest.json': binding['manifestSHA256'], **binding['payloadSHA256']}
    payload = {}
    for name in ('manifest.json', *FILES):
        path = args.dataset / name
        if path.is_symlink() or not path.is_file():
            raise ValueError('Dataset files must be regular files')
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != expected[name]:
            raise ValueError('Dataset changed after scope validation')
        payload['dataset/' + name] = content

    attribution = io.StringIO()
    writer = csv.writer(attribution)
    writer.writerow(['record', 'source', 'licence', 'licence URL', 'creator', 'changes', 'credit line'])
    details = record_details(binding)
    gallery_credits = {f"gallery:{row['speciesId']}:{row['rank']}":row['credit'] for row in binding['gallery']['items']}
    for row in ledger['decisions']:
        for url in details[row['recordKey']]['urls']:
            fields = (row['recordKey'], url, row['exactLicenseName'], row['licenseUrl'], row['creatorCredit'],
                      row['changesMade'], gallery_credits.get(row['recordKey'], ''))
            writer.writerow(safe_csv_cell(value) for value in fields)
    payload['ATTRIBUTION.csv'] = attribution.getvalue().encode()
    proof = {'scope':args.scope, 'packageVersion':binding['packageVersion'],
             'datasetManifestSHA256':binding['manifestSHA256'],
             'ownerDecisionSHA256':hashlib.sha256(decision_bytes).hexdigest(),
             'ledgerSHA256':hashlib.sha256(ledger_bytes).hexdigest(), 'runtimeSHA256':runtime_hash}
    return payload, proof


def build(args):
    if args.out.exists():
        raise FileExistsError(args.out)
    commit = subprocess.check_output(['git', 'rev-parse', '--verify', '--end-of-options', args.ref + '^{commit}'], text=True).strip()
    if args.scope == 'source_only':
        if any((args.dataset, args.ledger, args.decision, args.evidence_dir, args.trusted_decision_sha256)):
            raise ValueError('Source-only bundles take no private inputs')
        payload, proof = {}, {'scope':'source_only'}
    else:
        if args.dataset and args.dataset.resolve() in args.out.resolve().parents:
            raise ValueError('Output cannot be inside the candidate package')
        payload, proof = read_release(args, commit)
    tree = subprocess.check_output(['git', 'rev-parse', commit + '^{tree}'], text=True).strip()
    # Include the public country contract when present, without collecting
    # unapproved data/reference/*.candidate.json drafts into a source bundle.
    optional = subprocess.check_output(['git', 'ls-tree', '--name-only', commit, '--',
                                        'superset', 'data/reference/countries.v1.json'], text=True).splitlines()
    archive = subprocess.check_output(['git', 'archive', '--format=tar', commit, '--', *SOURCE_PATHS, *optional])
    manifest = dict(proof, schemaVersion=1, sourceCommit=commit, sourceTree=tree,
                    files={})
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        zip_path = Path(temp)/'delivery.zip'
        with ZipFile(zip_path, 'x', ZIP_DEFLATED) as bundle:
            def add(name, content):
                bundle.writestr(name, content)
                manifest['files'][name] = hashlib.sha256(content).hexdigest()
            with tarfile.open(fileobj=io.BytesIO(archive), mode='r:') as source:
                for member in source:
                    if member.isdir():
                        continue
                    if not member.isfile():
                        raise ValueError('Source archive has a non-regular file: ' + member.name)
                    with source.extractfile(member) as file:
                        add('source/' + member.name, file.read())
            for name, content in payload.items():
                add(name, content)
            note = ('Source-only bundle. Supply an independently authorized candidate package to start Grafana.'
                    if args.scope == 'source_only' else
                    f'Data included for {args.scope}. Use the dataset directory with source/docker-compose.yaml. '
                    'Keep the bundled attribution with the data.')
            add('DELIVERY.md', (note+'\n\nBuild instructions: source/README.md. Evidence: source/docs/bonus-evidence.md.\n').encode())
            bundle.writestr('BUNDLE-MANIFEST.json', json.dumps(manifest, indent=2, sort_keys=True)+'\n')
        os.chmod(zip_path, 0o600)
        os.link(zip_path, args.out)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scope', choices=('source_only', *DATA_SCOPES), default='source_only')
    parser.add_argument('--ref', default='HEAD')
    for key in ('out', 'dataset', 'ledger', 'decision', 'evidence-dir'):
        parser.add_argument('--'+key, type=Path, required=key == 'out')
    parser.add_argument('--trusted-decision-sha256')
    args = parser.parse_args()
    try:
        result = build(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
    print(json.dumps({key:result[key] for key in ('scope', 'sourceCommit', 'sourceTree')}))


if __name__ == '__main__':
    main()
