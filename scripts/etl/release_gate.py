"""Scope-specific structural validation. Distribution is blocked until full rights evidence is implemented."""
import argparse
import hashlib
import json
from pathlib import Path
from review_decisions import package_binding, validate_ledger, meaningful, is_iso_timestamp, private_json

SCOPES={'local_review','cats_distribution','public_distribution'}


def validate_decision(decision,binding,ledger_bytes,ledger_result,expected_scope):
    errors=[]
    if not isinstance(decision,dict): return ['decision must be an object']
    if type(decision.get('schemaVersion')) is not int or decision['schemaVersion']!=1: errors.append('unsupported decision schema')
    if expected_scope not in SCOPES or decision.get('scope')!=expected_scope: errors.append('scope mismatch')
    if expected_scope!='local_review': errors.append('distribution HOLD: static Story/Oracle, provider terms, privacy and attribution evidence not yet implemented')
    if decision.get('status')!='APPROVED': errors.append('decision status is not APPROVED')
    if not meaningful(decision.get('owner')): errors.append('missing or placeholder owner')
    if not is_iso_timestamp(decision.get('approvedAt')): errors.append('invalid approvedAt')
    for key in ('packageVersion','snapshotVersion','manifestSHA256'):
        if decision.get(key)!=binding[key]: errors.append(key+' mismatch')
    if decision.get('payloadSHA256')!=binding['payloadSHA256']: errors.append('payload hash mismatch')
    if decision.get('ledgerSHA256')!=hashlib.sha256(ledger_bytes).hexdigest(): errors.append('ledger hash mismatch')
    if decision.get('blockers')!=[]: errors.append('decision must explicitly have no blockers')
    if not ledger_result['valid']: errors.append('ledger is invalid')
    s=ledger_result['summary']; count=s.get('required',0)
    if not count or s.get('byDecision',{}).get('ACCEPT',0)!=count: errors.append('ledger has unresolved decisions')
    return errors


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('dataset','ledger','decision','report'): p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--scope',choices=sorted(SCOPES),required=True); a=p.parse_args()
    b=package_binding(a.dataset); raw=a.ledger.read_bytes(); result=validate_ledger(json.loads(raw),b)
    errors=validate_decision(json.loads(a.decision.read_text()),b,raw,result,a.scope)
    private_json(a.report,{'status':'LOCAL_REVIEW_STRUCTURE_PASS' if not errors else 'HOLD','scope':a.scope,'publicationApproved':False,'errors':errors,'ledger':result['summary']})
    if errors: raise SystemExit('HOLD: '+ '; '.join(errors))

if __name__=='__main__': main()
