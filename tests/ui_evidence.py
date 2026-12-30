"""Bind measurements to one build. No GUI or network dependency."""
import hashlib
import json
import os
from pathlib import Path
import zipfile


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def identity(app, version, mode):
    if mode not in ('probe', 'regular'):
        raise ValueError('Specify probe or regular build')
    return dict(app=app, version=version, mode=mode, platform='Windows_x64',
                repository=os.environ['GITHUB_REPOSITORY'], commit=os.environ['GITHUB_SHA'],
                run=os.environ['GITHUB_RUN_ID'], attempt=os.environ['GITHUB_RUN_ATTEMPT'])


def filename(build):
    return ('{app}_{version}_{platform}_{mode}_{run}-{attempt}_'.format(**build)
            + build['commit'][:12] + '.zip')


def describe(path, build):
    if path.name != filename(build):
        raise ValueError('Archive identity mismatch')
    with zipfile.ZipFile(path) as archive:
        member, = [item for item in archive.infolist()
                   if Path(item.filename).name == build['app']+'.exe'
                   and '_internal' not in Path(item.filename).parts]
        with archive.open(member) as stream:
            binary = hashlib.file_digest(stream, 'sha256').hexdigest()
    return dict(build, archive=path.name, archive_sha256=digest(path),
                executable=member.filename, exe_sha256=binary)


def checked(path, app, version, binary):
    record = json.loads(path.with_name('build.json').read_text(encoding='utf-8'))
    build = identity(app, version, record['mode'])
    if record != describe(path, build) or record['exe_sha256'] != binary:
        raise ValueError('Build, archive or extracted EXE mismatch')
    return record


def check_speed(row, reference):
    """Previous comparable first/repeat run plus noise allowance and a hard ceiling."""
    index = (96, 120, 144).index(row['target']) * 2 + row['iteration']
    previous = reference['seconds'][index]
    limit = min(5.0, previous + max(1.0, previous * .65))
    visible = row['visible'][0][0]
    if not 0 <= visible <= limit:
        raise ValueError(f'Start {visible}s exceeds {limit:.3f}s (reference {previous}s)')
    for key in ('first', 'settled'):
        observation = row[key]
        for field in ('foreground', 'active', 'focus', 'enabled', 'responded'):
            if observation[field] is not True:
                raise ValueError(f'{key}: {field} failed')
        if not 0 <= observation['delay'] <= .35:
            raise ValueError(f'{key}: message processing blocked')
    if not visible <= row['first']['ready'] <= visible + .5:
        raise ValueError('No prompt response after showing the window')
    if not row['tab_seconds'] or not 0 < row['tab_seconds'] <= .75:
        raise ValueError('No timely visible keyboard response')


def report(folder, record, reference, status):
    payload = dict(record, reference=reference, launch_status=status)
    (folder/'launch-build.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as stream:
            stream.write('### Launch check · {app} {version} · {platform} · {mode} · {launch_status}\n\n'
                         'Run [{run}, attempt {attempt}](https://github.com/{repository}/actions/runs/{run}/attempts/{attempt})'
                         ' · Commit `{commit}`\n\nArchive `{archive}` · SHA-256 `{archive_sha256}`'
                         '\n\nExecutable `{executable}` · SHA-256 `{exe_sha256}`\n\n'.format(**payload))
