"""Verify a signed private draft candidate before installing it on disposable emulators."""
import hashlib,json,os,re,subprocess,zipfile
from pathlib import Path
p=json.loads(Path('upgrade-request.json').read_text())
out=Path('ci-upgrade');out.mkdir(exist_ok=True)
assert re.fullmatch(r'\d+\.\d+\.\d+',p['version']) and re.fullmatch(r'\d+\.\d+\.\d+',p['previous_version'])
assert p['source_commit']==os.environ['GITHUB_SHA']
assert p['certificate_sha256']=='418c3e9186b55f3122cc559bdaa4d0610f65cd020a061987e0345625557441c3'
assert p['candidate_tag']=='candidate-'+p['version']
signers=list(Path(os.environ['ANDROID_HOME'],'build-tools').glob('*/apksigner'))
assert signers
signer=sorted(signers,key=lambda f:f.parent.name)[-1]
for version,digest in ((p['previous_version'],p['previous_sha256']),(p['version'],p['sha256'])):
    name=f'GhostKeys-{version}-android.apk'
    tag='v'+version if version==p['previous_version'] else p['candidate_tag']
    # Published-by-tag endpoints exclude private drafts. Resolve a unique release/asset ID.
    repo=os.environ['GITHUB_REPOSITORY']
    releases=json.loads(subprocess.check_output(['gh','api','--paginate','--slurp',f'repos/{repo}/releases?per_page=100'],text=True))
    matches=[release for page in releases for release in page if release['tag_name']==tag]
    assert len(matches)==1,'Release tag must identify exactly one accessible release'
    release=matches[0]
    assert release['draft']==(version==p['version']),'Candidate must be draft; previous must be published'
    assets=[asset for asset in release['assets'] if asset['name']==name]
    assert len(assets)==1,'Exactly one APK asset required'
    asset=assets[0]
    assert asset['digest']=='sha256:'+digest,'Release asset digest differs from the request'
    with (out/name).open('wb') as stream:
        subprocess.run(['gh','api',f'repos/{repo}/releases/assets/{asset["id"]}',
                        '-H','Accept: application/octet-stream'],stdout=stream,check=True)
    assert (out/name).stat().st_size==asset['size']
    apk=out/name;assert hashlib.sha256(apk.read_bytes()).hexdigest()==digest
    if version==p['version']:assert apk.stat().st_size==p['size']
    result=subprocess.check_output([str(signer),'verify','--verbose','--print-certs',str(apk)],text=True)
    (out/f'signature-{version}.txt').write_text(result)
    assert {s.lower() for s in re.findall(r'certificate SHA-256 digest:\s*([0-9a-fA-F]{64})',result)}=={p['certificate_sha256']}
def entries(apk):
    with zipfile.ZipFile(apk) as z:return {n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not re.fullmatch(r'META-INF/(?:MANIFEST\.MF|[^/]+\.(?:SF|RSA|DSA|EC))',n,re.I)}
assert entries(out/f'GhostKeys-{p["version"]}-android.apk')==entries('ci-build/app/build/outputs/apk/release/app-release-unsigned.apk')
print('Previous and candidate APK digests/certificates verified; candidate matches the tested source artifact.')
