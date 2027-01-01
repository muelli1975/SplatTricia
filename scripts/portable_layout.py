"""Install guides into a clean, disposable package tree and check its public files."""
import argparse
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ('README_DE.md', 'README_EN.md')
LICENSE = ROOT / 'LICENSE'
if not LICENSE.is_file():
    LICENSE = ROOT / 'LICENSE.txt'
NOTICE = ('THIRD_PARTY_NOTICES.md', 'THIRD_PARTY.md', 'LICENSES.txt')
OBSOLETE = ('README_DE.txt', 'README_EN.txt', 'README.md', 'README_DE_EN.txt', 'QUICKSTART.md', 'INSTALLATION.txt')
STATE = ('settings.json', 'image-settings.json', 'chat.json', 'presets.json', 'recovery.dido',
         'chat', 'logs', 'history', 'output', 'work', '_temp', 'paused-export.json')


def sources():
    return {**{name: ROOT / 'docs' / 'portable' / name for name in GUIDES},
            'LICENSE.txt': LICENSE}


def check(names, read):
    names = set(names)
    guides = {n for n in names if n.lower().startswith(('readme', 'liesmich', 'quickstart'))}
    unexpected = names.intersection((*STATE, *OBSOLETE, *NOTICE, 'LICENSE'))
    if guides != set(GUIDES) or unexpected:
        raise ValueError(f'Portable layout mismatch: {guides}, {unexpected}')
    for name, src in sources().items():
        if read(name) != src.read_bytes():
            raise ValueError(f'Package differs from {src}')
    print('Verified both portable guides, license and clean initial state.')


def verify(package):
    if package.is_dir():
        check((p.name for p in package.iterdir()), lambda name: (package / name).read_bytes())
    else:
        with zipfile.ZipFile(package) as archive:
            roots = [n[:-len(GUIDES[0])] for n in archive.namelist()
                     if n.split('/')[-1] == GUIDES[0] and n.count('/') <= 1]
            if len(roots) != 1:
                raise ValueError(f'Expected one application folder, found {roots}')
            prefix, = roots
            check((n[len(prefix):].split('/')[0] for n in archive.namelist() if n.startswith(prefix)),
                  lambda name: archive.read(prefix + name))


def install(package):
    package = package.resolve(strict=True)
    # This function is for build staging only. Never clean an installed program.
    if package == ROOT or ROOT not in package.parents or package.relative_to(ROOT).parts[0] not in (
            'build', 'dist', 'portable', 'package', 'release', 'staging', 'preview', 'output', 'stage'):
        raise ValueError(f'Not a staging directory: {package}')
    for name in (*STATE, *sources(), *NOTICE, *OBSOLETE, 'LICENSE', 'licenses'):
        path = package / name
        if path.is_symlink() or (name in STATE and path.exists()):
            raise ValueError(f'Unexpected package data or link: {path}')
    for name, src in sources().items():
        shutil.copyfile(src, package / name)
    for name in NOTICE:
        src = package / name
        if src.is_file():
            dst = package / 'licenses' / name
            dst.parent.mkdir(exist_ok=True)
            if dst.exists() and dst.read_bytes() != src.read_bytes():
                raise ValueError(f'Conflicting license notices: {dst}')
            src.replace(dst)
    for name in (*OBSOLETE, 'LICENSE'):
        (package / name).unlink(missing_ok=True)
    verify(package)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('--install', action='store_true')
    args = parser.parse_args()
    (install if args.install else verify)(args.package)
