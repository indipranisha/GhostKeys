"""Build an unsigned macOS online setup package (run on macOS with Xcode tools)."""
import argparse
import plistlib
import shutil
import subprocess
import tempfile
from pathlib import Path


def build(output):
    source = Path(__file__).resolve().parent
    from updater import BRANCH
    if BRANCH not in ('sender-macos', 'receiver-macos'):
        raise ValueError('This package builder supports macOS roles only.')
    title = BRANCH.split('-')[0].title()
    version = (source / 'VERSION').read_text().strip()
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    filename = f'Install GhostKeys {title}.command'
    with tempfile.TemporaryDirectory(prefix='ghostkeys-package-') as temporary:
        stage = Path(temporary)
        contents = stage / f'Applications/GhostKeys {title} Setup.app/Contents'
        (contents / 'MacOS').mkdir(parents=True)
        (contents / 'Resources').mkdir()
        shutil.copy2(source / filename, contents / 'Resources' / filename)
        executable = contents / 'MacOS/setup'
        executable.write_text('#!/bin/sh\nexec /usr/bin/open -a Terminal "$(dirname "$0")/../Resources/' + filename + '"\n')
        executable.chmod(0o755)
        with (contents / 'Info.plist').open('wb') as target:
            plistlib.dump({'CFBundleIdentifier': 'dev.ghostkeys.setup.' + BRANCH,
                          'CFBundleName': f'GhostKeys {title} Setup',
                          'CFBundleExecutable': 'setup', 'CFBundlePackageType': 'APPL',
                          'CFBundleShortVersionString': version, 'CFBundleVersion': version}, target)
        subprocess.run(['pkgbuild', '--root', str(stage), '--identifier', 'dev.ghostkeys.setup.' + BRANCH,
                        '--version', version, '--install-location', '/', str(output)], check=True)
    payload = subprocess.check_output(['pkgutil', '--payload-files', str(output)], text=True)
    if filename not in payload:
        raise RuntimeError('Setup launcher missing from package.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', help='Destination .pkg file')
    build(parser.parse_args().output)
