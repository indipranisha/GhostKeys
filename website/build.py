"""Build the public static site using the shared documentation media library."""
from pathlib import Path
import argparse,shutil
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
source=Path(__file__).resolve().parent;repo=source.parent;out=args.output.resolve()
if out==source or out==repo or out in source.parents:raise SystemExit('Choose a separate build output directory')
out.mkdir(parents=True,exist_ok=True)
for name in ['index.html','styles.css','downloads.js','robots.txt','sitemap.xml']:shutil.copy2(source/name,out/name)
shutil.copytree(source/'assets',out/'assets',dirs_exist_ok=True)
shutil.copytree(repo/'docs/video-library',out/'videos',dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.zip','__pycache__','.DS_Store'))
print(out)
