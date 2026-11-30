"""Reassemble a locally signed APK without uploading its private signing key to CI."""
import base64,hashlib,json,os,re,subprocess,zipfile
from pathlib import Path

def api(path):return json.loads(subprocess.check_output(['gh','api',path]))
repo=os.environ['GITHUB_REPOSITORY']
payload=json.loads(Path('release-payload.json').read_text())
assert payload['version']=='1.3.0' and payload['file_name']=='GhostKeys-1.3.0-android.apk'
for role in payload['verification']['roles']:
    run=api(f'/repos/{repo}/actions/runs/{role["run_id"]}')
    assert run['conclusion']=='success' and run['head_sha']==role['commit'],role['role']
assert payload['verification']['roles'][-1]['role']=='sender-android'
assert payload['source_run_id']==payload['verification']['roles'][-1]['run_id']
output=Path(payload['file_name'])
with output.open('wb') as out:
    for sha in payload['chunks']:
        assert re.fullmatch('[0-9a-f]{40}',sha)
        blob=api(f'/repos/{repo}/git/blobs/{sha}')
        assert blob['encoding']=='base64'
        data=base64.b64decode(blob['content']);assert len(data)<=1024*1024
        assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==sha
        out.write(data)
assert output.stat().st_size==payload['size']
assert hashlib.sha256(output.read_bytes()).hexdigest()==payload['sha256']
artifacts=api(f'/repos/{repo}/actions/runs/{payload["source_run_id"]}/artifacts')['artifacts']
artifact=next(a for a in artifacts if a['name']=='ghostkeys-android-build' and not a['expired'])
with Path('source-build.zip').open('wb') as f:subprocess.run(['gh','api',f'/repos/{repo}/actions/artifacts/{artifact["id"]}/zip'],stdout=f,check=True)
with zipfile.ZipFile('source-build.zip') as archive:
    path=next(n for n in archive.namelist() if n.endswith('app-release-unsigned.apk'))
    Path('unsigned.apk').write_bytes(archive.read(path))
    dep=next(n for n in archive.namelist() if n.endswith('dependencies.txt'))
    Path('dependencies.txt').write_bytes(archive.read(dep))
def entries(path):
    with zipfile.ZipFile(path) as z:
        return {n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()
                if not re.fullmatch(r'META-INF/(?:MANIFEST\.MF|[^/]+\.(?:SF|RSA|DSA|EC))',n,re.I)}
assert entries(output)==entries('unsigned.apk'),'Signed APK content differs from the verified source build'
Path(output.name+'.sha256').write_text(payload['sha256']+'  '+output.name+'\n')
Path('verification.json').write_text(json.dumps(payload['verification'],indent=2)+'\n')
Path('release-notes.md').write_text(payload['notes'])
Path('expected-certificate.txt').write_text(payload['certificate_sha256'])
checksums=[payload['sha256']+'  '+output.name]
for role in payload['verification']['roles']:
    assert role['role'] in ('sender-linux','sender-windows','receiver-macos','receiver-linux','receiver-windows','sender-android')
    assert re.fullmatch('[0-9a-f]{40}',role['commit'])
    archive=Path(f'GhostKeys-1.3.0-{role["role"]}-source.zip')
    with archive.open('wb') as stream:
        subprocess.run(['gh','api',f'/repos/{repo}/zipball/{role["commit"]}'],stdout=stream,check=True)
    with zipfile.ZipFile(archive) as source:
        assert source.testzip() is None
    checksums.append(hashlib.sha256(archive.read_bytes()).hexdigest()+'  '+archive.name)
Path('SHA256SUMS').write_text('\n'.join(checksums)+'\n')
print('Verified APK bytes, source-build provenance and all six native CI runs.')
