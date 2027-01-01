"""Evaluate recorded Windows measurements without importing the GUI or Win32."""
try:
    from .ui_actions import HELP as HELP_APPS, check_actions
except ImportError:
    from ui_actions import HELP as HELP_APPS, check_actions


def _inside(rect, work):
    x, y, right, bottom = rect
    left, top, end, lower = work
    return left <= x < right <= end and top <= y < bottom <= lower


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _launch(row, has_help):
    _require(row['exit'] == 0, 'nonzero exit code')
    frames = row['visible']
    _require(len(frames) == 1 and frames[0][2] == row['frame'], 'missing or unstable startup window')
    if has_help and row['iteration'] == 1:
        _require(len(row['help']) == 2, 'expected two F1 dialogs on restart')
    for title, bounds, closed, returned in row.get('help', []):
        _require(title and closed is True and returned is True and _inside(bounds, row['work']),
                 'F1 dialog out of bounds, still visible or focus not returned')


def _interactive(row, app, review):
    has_help = app in HELP_APPS
    probe = row['probe']
    _require(not probe.get('error'), f"probe error: {probe.get('error')}")
    _require(probe['complete'] is True, 'incomplete probe')
    _require(probe['dpi'] == row['target'], 'probe DPI mismatch')
    _require(probe['problems'] == [], f"probe problems: {probe['problems']}")
    _require(probe['moved'] == [], f"controls moved: {probe['moved']}")
    _require(row['inside'] is True, 'main window outside desktop')
    if has_help or 'help' in row:
        title, _, dpi = row['help']
        _require(title and dpi == row['target'] and row['escape'] is True,
                 'F1 dialog missing, wrong DPI or Escape failed')
    if (has_help and review) or 'help_return' in row:
        _require(row.get('help_return') is True, 'help did not return focus')
    if not review:
        return
    check_actions(app,row)
    if has_help:
        expected = 'F1 · Bedienhilfe' if row['lang'] == 'de' else 'F1 · Controls'
        label, (x, y, right, bottom) = row['help_button']
        scale = row['target'] / 96
        _require(label == expected and right - x >= 112 * scale - 1 and bottom - y >= 28 * scale - 1,
                 'wrong F1 button label or size')
        caption, bounds = row['help_click']
        _require(caption == title and _inside(bounds, row['work']), 'help button failed')


def validate(rows, app, sha, *, launch=False, review=False):
    """Fail the script on any bad measurement or missing/duplicate test case."""
    key, variants = ('iteration', (0, 1)) if launch else ('lang', ('de', 'en'))
    pending = {(dpi, variant) for dpi in (96, 120, 144) for variant in variants}
    errors = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f'invalid record at index {index}')
            continue
        case = (row.get('target'), row.get(key))
        try:
            _require(case in pending, 'duplicate or unexpected case')
            pending.remove(case)
            for field in ('failure', 'review_error'):
                _require(not row.get(field), f"{field}: {str(row.get(field))[-500:]}")
            _require(row['exe_sha256'] == sha, 'EXE hash mismatch')
            _require(row['monitor'] == row['window'] == row['target'], 'monitor/window DPI mismatch')
            _require(row['responsive'] is True, 'unresponsive window')
            if launch and not _inside(row['frame'], row['work']):
                # The OS chooses the main window's start position. Keep the
                # original bounds, reject an oversized or unreachable window.
                x, y, right, bottom = row['frame']
                l, t, r, b = row['work']
                _require(0 < right - x <= r - l and 0 < bottom - y <= b - t,
                         'window exceeds work area size')
                _require(t <= y < b and min(right, r) - max(x, l) >= 64 and y + 24 <= b,
                         'window title bar unreachable')
                print(f"::warning::Windows placement {app} {case}: {row['frame']} outside {row['work']}")
            elif review:
                _require(_inside(row['frame'], row['work']), 'window outside work area')
            if launch:
                _launch(row, app in HELP_APPS)
            else:
                _interactive(row, app, review)
        except KeyError as exc:
            errors.append(f'{case}: missing {exc}')
        except (TypeError, IndexError, ValueError) as exc:
            errors.append(f'{case}: {exc}'[:600])
    if pending:
        errors.append(f'missing cases: {sorted(pending)}')
    if errors:
        filename = 'normal.json' if launch else 'results.json'
        raise SystemExit(f"{app} {filename}\n" + "\n".join(errors))
