"""Bind measurements to one build. No GUI or network dependency."""
import hashlib
import math
from statistics import median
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


def _seconds(value, *, zero=False):
    if (type(value) not in (int, float) or not math.isfinite(value)
            or value < 0 or (not zero and value == 0)):
        raise ValueError(f'Invalid launch time: {value!r}')
    return value


def check_window(row):
    """Check usability on every single launch, including the initial series."""
    visible = _seconds(row['visible'][0][0])
    for key in ('first', 'settled'):
        observation = row[key]
        for field in ('foreground', 'active', 'focus', 'enabled', 'responded'):
            if observation[field] is not True:
                raise ValueError(f'{key}: {field} failed')
        if _seconds(observation['delay'], zero=True) > .35:
            raise ValueError(f'{key}: message processing blocked')
    if not visible <= _seconds(row['first']['ready']) <= visible + .5:
        raise ValueError('No prompt response after showing the window')


def check_speed(row):
    check_window(row)
    if _seconds(row['tab_seconds']) > .75:
        raise ValueError('No timely visible keyboard response')


# Keep the original six measurements separate. Each subsequent series repeats
# the same DPI order and profile setup in the same unpacked application.
ROUNDS = ('initial', 'control-1', 'control-2', 'control-3')


def _allowance(seconds):
    return round(seconds + max(1.0, seconds * .65), 6)


def evaluate_startup(series, reference, build, protocol, order):
    """Return all cases before raising on a sustained, comparable slowdown."""
    if reference['app'] != build['app'] or len(reference['seconds']) != 6:
        raise ValueError('Invalid launch reference')
    if set(order) != {96, 120, 144} or len(order) != 3 or len(series) != len(ROUNDS):
        raise ValueError('Incomplete startup series')
    cases = [(dpi, i) for dpi in order for i in (0, 1)]
    for name, rows in zip(ROUNDS, series):
        if [(r['target'], r['iteration']) for r in rows] != cases:
            raise ValueError(f'{name}: missing, duplicate or reordered launch')
        for row in rows:
            if row['round'] != name or row.get('failure') or row.get('error'):
                raise ValueError(f'{name}: invalid measurement')
            if row['exe_sha256'] != build['exe_sha256'] or row['exit'] != 0:
                raise ValueError(f'{name}: wrong executable or abnormal exit')
            if protocol == 'passive':
                check_window(row)
            else:
                check_speed(row)

    # A probe or historical single run is not a calibrated regular package.
    # Only use a reviewed baseline for the exact protocol and launch order.
    result = []
    for pos, (dpi, iteration) in enumerate(cases):
        index = (96, 120, 144).index(dpi) * 2 + iteration
        history = _allowance(_seconds(reference['seconds'][index]))
        initial, *values = (rows[pos]['visible'][0][0] for rows in series)
        typical = median(values)
        key = '/'.join([build['app'], build['version'], build['platform'], build['mode'],
                        protocol, '-'.join(map(str, order)), str(dpi), str(iteration)])
        limit = 5.0
        baseline = reference.get('medians', {}).get(key)
        if baseline is not None:
            if not baseline['evidence'].strip():
                raise ValueError('Missing median evidence')
            limit = min(limit, _allowance(_seconds(baseline['seconds'])))
        exception = reference.get('exceptions', {}).get(key)
        if exception is not None:
            if not exception['reason'].strip() or not exception['evidence'].strip():
                raise ValueError('Missing exception justification or evidence')
            limit = _seconds(exception['seconds'])
        notices = []
        initial_hint = min(history, limit)
        if pos == 0:
            # The first process on a runner is never compared to a warm median.
            initial_hint = 5.0
            origin = reference.get('regular_timing_run')
            if baseline and origin and origin['workflow_job'] == baseline['evidence']:
                initial_hint = min(initial_hint, _allowance(_seconds(origin['first'])))
        if initial > initial_hint:
            notices.append('initial launch')
        if any(v > min(history, limit) for v in values):
            notices.append('slow control')
        if typical > history:
            notices.append('review historical trend')
        result.append(dict(case=key, initial=initial, controls=values, median=typical,
                           initial_hint=initial_hint, historical_hint=history, limit=limit,
                           exception=exception,
                           warnings=notices, blocked=typical > limit))
    return result


def assess_startup(folder, series, reference, build, protocol, order):
    results = evaluate_startup(series, reference, build, protocol, order)
    (folder / f'startup-{protocol}.json').write_text(json.dumps(
        dict(build=build, reference=reference, cases=results), indent=2), encoding='utf-8')
    for row in results:
        print('STARTUP', json.dumps(row), flush=True)
        if row['warnings'] or row['blocked']:
            level = 'error' if row['blocked'] else 'warning'
            detail = ', '.join(row['warnings'])
            print(f"::{level}::{row['case']} {detail}, initial {row['initial']}s, "
                  f"initial hint {row['initial_hint']}s, controls {row['controls']}, median {row['median']}s, "
                  f"historical hint {row['historical_hint']}s, limit {row['limit']}s", flush=True)
    if any(row['blocked'] for row in results):
        raise ValueError('Repeated slow startup requires review')


def report(folder, record, reference, status):
    payload = dict(record, reference=reference, launch_status=status)
    (folder/'launch-build.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as stream:
            stream.write('### Launch check · {app} {version} · {platform} · {mode} · {launch_status}\n\n'
                         'Run [{run}, attempt {attempt}](https://github.com/{repository}/actions/runs/{run}/attempts/{attempt})'
                         ' · Commit `{commit}`\n\nArchive `{archive}` · SHA-256 `{archive_sha256}`'
                         '\n\nExecutable `{executable}` · SHA-256 `{exe_sha256}`\n\n'.format(**payload))
