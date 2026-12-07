"""Build the public static site using the shared documentation media library."""
from pathlib import Path
import argparse,shutil,re,hashlib
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
source=Path(__file__).resolve().parent;repo=source.parent;out=args.output.resolve()
if out==source or out==repo or out in source.parents:raise SystemExit('Choose a separate build output directory')
out.mkdir(parents=True,exist_ok=True)
for name in ['index.html','styles.css','downloads.js','robots.txt','sitemap.xml']:shutil.copy2(source/name,out/name)
shutil.copytree(source/'assets',out/'assets',dirs_exist_ok=True)
shutil.copytree(repo/'docs/video-library',out/'videos',dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.zip','__pycache__','.DS_Store'))
# Use one tag source for every published HTML page, including the video gallery.
# The standalone documentation/library downloads keep their original source HTML.
start='<!-- GhostKeys Google Analytics: start -->'
end='<!-- GhostKeys Google Analytics: end -->'
tag=(source/'google-tag.html').read_text().strip()
if not re.search(r'https://www\.googletagmanager\.com/gtag/js\?id=G-[A-Z0-9]+',tag):
    raise SystemExit('The verified GhostKeys Google tag is missing')
html_pages=sorted(out.rglob('*.html'))
for page in html_pages:
    content=page.read_text()
    if content.count(start)!=content.count(end) or content.count(start)>1:
        raise SystemExit(f'Invalid tracking markers: {page}')
    content=re.sub(re.escape(start)+r'.*?'+re.escape(end), '', content, flags=re.S)
    if 'googletagmanager.com/gtag/js' in content:
        raise SystemExit(f'Unmanaged Google tag would cause duplicate tracking: {page}')
    if len(re.findall(r'<head(?:\s[^>]*)?>',content,flags=re.I))!=1:
        raise SystemExit(f'Expected one HTML head: {page}')
    content=re.sub(r'<head(?:\s[^>]*)?>',lambda m:m.group(0)+'\n'+start+'\n'+tag+'\n'+end+'\n',content,count=1,flags=re.I)
    page.write_text(content)
# The published gallery HTML includes the tag, so refresh its output checksums.
checksums=out/'videos/SHA256SUMS.txt'
if checksums.exists():
    refreshed=[]
    for entry in checksums.read_text().splitlines():
        _,name=entry.split('  ',1)
        target=checksums.parent/name
        if target.is_file():
            refreshed.append(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+name)
    checksums.write_text('\n'.join(refreshed)+'\n')
print(f'{out} ({len(html_pages)} tracked HTML pages)')
