"""Resolve an exact-commit source gate and signed candidate; the owner key stays local."""
import json,os,re,subprocess,time
from pathlib import Path

PINNED_CERTIFICATE='418c3e9186b55f3122cc559bdaa4d0610f65cd020a061987e0345625557441c3'

def api(path):
    result=subprocess.run(['gh','api',path],capture_output=True,text=True,timeout=30)
    if result.returncode:
        if 'HTTP 404' in result.stderr:return None
        raise RuntimeError('GitHub release gate API failed: '+result.stderr.strip())
    return json.loads(result.stdout)

def main():
    request=Path('upgrade-request.json');p=json.loads(request.read_text())
    for key in ('version','previous_version'):assert re.fullmatch(r'\d+\.\d+\.\d+',p[key]),key
    assert tuple(map(int,p['previous_version'].split('.')))<tuple(map(int,p['version'].split('.')))
    assert p['candidate_tag']=='candidate-'+p['version']
    assert re.fullmatch(r'[0-9a-f]{64}',p['previous_sha256'])
    assert p['certificate_sha256']==PINNED_CERTIFICATE
    repo=os.environ['GITHUB_REPOSITORY'];head=os.environ['GITHUB_SHA']
    assert re.fullmatch(r'[0-9a-f]{40}',head)
    deadline=time.monotonic()+30*60;last=None
    while time.monotonic()<deadline:
        runs=api(f'repos/{repo}/actions/workflows/android.yml/runs?branch=sender-android&head_sha={head}&event=push&per_page=20')
        matches=[r for r in (runs or {}).get('workflow_runs',[]) if r['head_sha']==head and r['event']=='push']
        run=max(matches,key=lambda r:r['id']) if matches else None
        if run and run['status']=='completed' and run['conclusion']!='success':
            raise RuntimeError('Exact-commit Android source gate did not pass: '+str(run['conclusion']))
        # The by-tag endpoint only returns published releases; private drafts are listed here.
        releases=api(f'repos/{repo}/releases?per_page=100')
        release=next((r for r in (releases or []) if r['tag_name']==p['candidate_tag']),None)
        asset=next((a for a in (release or {}).get('assets',[]) if a['name']==f'GhostKeys-{p["version"]}-android.apk'),None)
        if run and run['conclusion']=='success' and release and asset:
            assert release['draft'] and not release['prerelease'],'Candidate must remain a private draft'
            assert release['target_commitish']==head,'Candidate must target the exact source commit'
            digest=asset.get('digest') or ''
            assert re.fullmatch(r'sha256:[0-9a-f]{64}',digest),'Candidate has no verified SHA256'
            assert 0<asset['size']<=100_000_000
            p.update(source_run_id=run['id'],source_commit=head,sha256=digest[7:],size=asset['size'])
            request.write_text(json.dumps(p,indent=2)+'\n')
            with open(os.environ['GITHUB_OUTPUT'],'a') as out:out.write(f'run_id={run["id"]}\n')
            print('Resolved successful exact-commit source run and signed draft asset:',run['id'],head,flush=True)
            return
        state=('source: '+(run['status'] if run else 'pending')+'; candidate: '+('uploaded' if asset else 'pending'))
        if state!=last:print(state,flush=True);last=state
        time.sleep(20)
    raise TimeoutError('No successful exact-commit source gate and signed candidate within 30 minutes')

if __name__=='__main__':main()
