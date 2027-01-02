"""Read-only delivery checks. Run outside the application. No automatic baseline updates."""
from __future__ import annotations

import argparse
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import stat
import sys
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
POLICY = json.loads((HERE / 'package_files.json').read_text(encoding='utf-8'))
APP = POLICY['application']


def native_target():
    if sys.platform == 'win32':
        return 'Windows_x64'
    if sys.platform == 'darwin':
        return 'macOS_AppleSilicon' if platform.machine() == 'arm64' else 'macOS_Intel'
    return 'Linux_x64'


@lru_cache(maxsize=None)
def profile(target):
    if target not in POLICY['targets']:
        raise ValueError(f'No reviewed package list for {APP} on {target}')
    entry = POLICY['targets'][target]
    allowed = set()
    for block in (POLICY['shared'], entry['files']):
        for folder, names in block.items():
            for name in names:
                path = f'{folder}/{name}' if folder else name
                if path in allowed or '/' in name or not name or clean(path) != path:
                    raise ValueError(f'Invalid package list entry: {path}')
                allowed.add(path)
    required = set(entry['required'])
    if not required or not required.issubset(allowed):
        raise ValueError(f'Invalid required paths: {required - allowed}')
    return frozenset(allowed), frozenset(required)


def clean(raw):
    name = raw.replace(chr(92), '/')
    if not name or any(x in ('', '.', '..') or ':' in x or x.endswith((' ', '.'))
                       or any(ord(c) < 32 for c in x) for x in name.split('/')):
        raise ValueError(f'Unsafe package path: {raw!r}')
    return name


def check_entries(entries, target):
    allowed, required = profile(target)
    present, aliases = set(), set()
    unexpected = []

    for raw, kind, link in entries:
        name = clean(raw)
        key = name.casefold() if target == 'Windows_x64' else name
        if key in aliases:
            raise ValueError(f'Duplicate package path: {name}')
        aliases.add(key)
        if kind == 'directory':
            continue
        if kind == 'link':
            if name not in POLICY['targets'][target]['links'] or not link or link.startswith(('/', chr(92))) or ':' in link:
                raise ValueError(f'Unexpected package link: {name}')
            parts = name.split('/')[:-1]
            for part in link.replace(chr(92), '/').split('/'):
                if part == '..':
                    if not parts:
                        raise ValueError(f'Escaping link: {name}')
                    parts.pop()
                elif part not in ('', '.'):
                    parts.append(part)
        elif kind != 'file':
            raise ValueError(f'Unsupported entry: {name}')
        if name not in allowed:
            unexpected.append(name)
        present.add(name)
    missing = required - present
    conflict = {str(parent) for p in present for parent in PurePosixPath(p).parents
                if str(parent) in present}
    if unexpected or missing or conflict:
        raise ValueError(f'{APP} {target}: unexpected ({len(unexpected)}) {sorted(unexpected)[:24]}, '
                         f'missing {sorted(missing)[:20]}, conflicting {sorted(conflict)[:10]}')
    return present


def directory_entries(root):
    for p in root.rglob('*'):
        mode = p.lstat().st_mode
        name = p.relative_to(root).as_posix()
        if stat.S_ISLNK(mode):
            yield name, 'link', os.readlink(p)
        elif stat.S_ISDIR(mode):
            yield name, 'directory', None
        else:
            yield name, 'file' if stat.S_ISREG(mode) else 'special', None


def archive_entries(path, target):
    def relative(name):
        name = clean(name.rstrip('/'))
        if name == APP:
            return ''
        if not name.startswith(APP + '/'):
            raise ValueError(f'Entry outside {APP}: {name}')
        return name[len(APP) + 1:]

    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            for info in z.infolist():
                raw = info.filename
                if target.startswith('macOS') and raw.startswith('__MACOSX/'):
                    if info.is_dir():
                        continue
                    side = PurePosixPath(clean(raw)).relative_to('__MACOSX')
                    peer = str(side.with_name(side.name[2:])) if side.name.startswith('._') else ''
                    if peer and (peer in names or peer + '/' in names):
                        with z.open(info) as s:
                            if s.read(4) == bytes.fromhex('00051607'):
                                continue
                    raise ValueError(f'Unpaired resource fork: {raw}')
                name = relative(raw)
                if info.is_dir() and not name:
                    continue
                mode = stat.S_IFMT(info.external_attr >> 16)
                if mode == stat.S_IFLNK and info.file_size < 4096:
                    yield name, 'link', z.read(info).decode()
                elif info.is_dir():
                    yield name, 'directory', None
                else:
                    yield name, 'file' if mode in (0, stat.S_IFREG) else 'special', None
    else:
        with tarfile.open(path, 'r:*') as archive:
            for info in archive:
                name = relative(info.name)
                if info.isdir() and not name:
                    continue
                if info.issym():
                    yield name, 'link', info.linkname
                elif info.islnk():
                    yield name, 'link', '/' if not relative(info.linkname) else info.linkname
                else:
                    yield name, 'directory' if info.isdir() else 'file' if info.isfile() else 'special', None


def verify(path, target=None):
    target = target or native_target()
    entries = directory_entries(path) if path.is_dir() else archive_entries(path, target)
    names = check_entries(entries, target)
    print(f'{APP} {target}: {len(names)} reviewed paths, all required components present')
    return names


def check_upgrade(fresh, updated, target=None):
    """Compare two disposable trees. Never synchronize or delete installed files."""
    if not fresh.is_dir() or not updated.is_dir() or fresh.samefile(updated):
        raise ValueError('Two independent installation trees required')
    left, right = verify(fresh, target), verify(updated, target)
    if left != right:
        raise ValueError(f'Upgrade inventory differs: {sorted(left ^ right)[:20]}')

    def content(path):
        if path.is_symlink():
            return ('link', os.readlink(path))
        with path.open('rb') as stream:
            return ('file', hashlib.file_digest(stream, 'sha256').digest())

    for name in sorted(left):
        if content(fresh / name) != content(updated / name):
            raise ValueError(f'Upgrade content differs: {name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('--target', choices=list(POLICY['targets']))
    parser.add_argument('--updated', type=Path, help='second disposable installation tree')
    args = parser.parse_args()
    if args.updated:
        check_upgrade(args.package, args.updated, args.target)
    else:
        verify(args.package, args.target)


def copy_sources(destination):
    """Build the source component from reviewed paths in this checkout."""
    import shutil
    root = HERE.parent
    root_path = destination.absolute()
    if (root_path.name != 'source' or root_path.parent.name != APP
            or root_path.resolve() != root_path or not root_path.is_relative_to(root)
            or root_path.relative_to(root).parts[0] not in
            ('build','dist','portable','release-stage','release','staging','preview','package','stage','output')):
        raise ValueError(f'Unexpected staging directory: {destination}')
    if not POLICY['source']:
        raise ValueError('This package has no source component')
    if destination.exists():
        shutil.rmtree(destination)
    for name in POLICY['source']:
        relative = clean(name)
        src = root / relative
        if not src.is_file() or src.is_symlink():
            raise ValueError(f'Missing source: {name}')
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
