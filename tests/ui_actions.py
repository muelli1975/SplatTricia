"""Required actions on a clean Windows desktop, independent of discovery."""
HOVER = {
    'AnaChroma': ('Einzelbild…', 'Single image…'),
    'DiaDoris': ('Wiedergabe', 'Play'),
    'Freeda': ('Preset speichern …', 'Save preset …'),
    'StereoFine': ('Vollbild', 'Fullscreen'),
    'Wigglinde': ('Auswählen', 'Choose'),
    **dict.fromkeys(('TransCora', 'Scalerina', 'DepthTricia', 'SplatTricia',
                     'Dreamhild', 'RestoRenate'), ('Start', 'Start')),
}
HELP = {
    'AnaChroma': ('Tastenkürzel', 'Keyboard shortcuts'),
    'Freeda': ('Tastenkürzel', 'Keyboard shortcuts'),
    'DiaDoris': ('Tastaturbefehle', 'Keyboard shortcuts'),
    'StereoFine': ('StereoFine – Bedienhilfe', 'StereoFine – Controls'),
    'Dreamhild': ('Bedienhilfe', 'Controls'),
    'RestoRenate': ('Bedienhilfe', 'Controls'),
}


def required_dialogs(app, lang):
    """Only non-destructive dialogs available at initial launch."""
    expected = {}
    if app in ('Scalerina', 'Dreamhild', 'RestoRenate'):
        label = 'Download models …' if lang == 'en' else 'Modelle vorab laden …'
        expected[label] = label
    if app in ('Dreamhild', 'RestoRenate'):
        caption = ('Prompt Assistant' if app == 'Dreamhild' else 'Prompt assistant') if lang == 'en' else 'Prompt-Assistenz'
        expected[caption+' …'] = caption
    if app == 'Dreamhild':
        caption = 'Queue' if lang == 'en' else 'Warteschlange'
        expected[caption+' …'] = caption
    if app == 'TransCora':
        caption = 'Audio options' if lang == 'en' else 'Tonoptionen'
        expected[caption+' …'] = caption
    return expected


def require(condition, why):
    if not condition:
        raise ValueError(why)


def inside(bounds, work):
    x, y, right, bottom = bounds
    return work[0] <= x < right <= work[2] and work[1] <= y < bottom <= work[3]


def check_menu_targets(row):
    """Match recorded clicks to every fully visible field from the same probe."""
    left, top, width, height = row['client']
    x0, y0, w0, h0 = row['probe']['root']
    require(min(width, height, w0, h0) > 0, 'invalid client or probe dimensions')
    sx, sy = width / w0, height / h0
    client = left, top, left + width, top + height
    expected = {}
    for index, field in enumerate(row['probe']['fields']):
        x, y, w, h = field[-1]
        x = left + round(sx * (x - x0))
        y = top + round(sy * (y - y0))
        bounds = x, y, x + round(sx * w), y + round(sy * h)
        if inside(bounds, client) and inside(bounds, row['work']):
            expected[index] = field[2], bounds
    require(expected and len(expected) == row['expected_menus'], 'wrong visible menu count')
    for index, text, bounds in row['menus']:
        require(type(index) is int and expected.pop(index, None) == (text, tuple(bounds)),
                f'wrong or duplicate menu target: {index}')
    require(not expected, f'missing menu clicks: {sorted(expected)}')


CHOICES = {'Wigglinde': 6, 'DepthTricia': 2, 'SplatTricia': 1}


def check_choices(app,row):
    """Check fields at their live pointer targets."""
    fields=row['probe']['fields']
    require(len(fields)==len(row['menus'])==row['expected_menus']==CHOICES[app],
            'missing selectors')
    require(len({field[0] for field in fields})==len(fields),'duplicate field')
    x,y,w,h=row['client']
    for index,(field,record) in enumerate(zip(fields,row['menus'])):
        require(isinstance(record,dict) and record.get('path')==field[0]
                and record.get('index')==index, f'wrong target {index}')
        require(all(record.get(k) is True for k in ('hit','pointer','focus','closed','unchanged')),
                f'missed or changed menu {index}')
        bounds=record['bounds']
        require(inside(bounds,(x,y,x+w,y+h)) and inside(bounds,row['work']), 'off-screen target')
        popup=record['popup']
        require(record.get('enabled') is True and popup and inside(popup,row['work'])
                and popup[0]<bounds[2] and bounds[0]<popup[2]
                and popup[1] <= bounds[3] + 12 and bounds[1] <= popup[3] + 12, f'wrong popup {index}')
        labels=record['options']
        require(labels and record.get('shown')==labels and field[2].strip() in labels,
                f'wrong contents {index}')


def check_actions(app, row):
    lang = row['lang']
    index = ('de', 'en').index(lang)
    label, bounds, changed, remaining = row['hover']
    require(label == HOVER[app][index], f'wrong hover target: {label}')
    require(inside(bounds, row['frame']) and row['hit'] is True, 'pointer missed control')
    width, height = bounds[2]-bounds[0], bounds[3]-bounds[1]
    require(changed and inside(changed, (0,0,width,height)), 'missing hover response')
    require(remaining is None, 'hover did not clear inside control')
    keys, change = row['nav']
    x, y, w, h = row['client']
    require(len(keys) == 4 and all(key is True for key in keys) and change
            and inside(change, row['work']) and inside(change, (x, y, x + w, y + h)),
            'no visible keyboard navigation inside the application')
    require(row['frame'] == row['restored'], 'window did not restore its bounds')
    if app in CHOICES:
        check_choices(app,row)
    else:
        check_menu_targets(row)
    if app in HELP:
        title, bounds, _ = row['help']
        require(title == HELP[app][index] and inside(bounds, row['work']), 'wrong F1 title or bounds')
        require(row['help_return'] is True and row['help_focus'] is True, 'lost F1 focus')
    expected = required_dialogs(app,lang)
    require(set(row['dialog_checks']) == set(expected), 'unexpected or missing dialog measurements')
    for label, title, bounds, closed in row['dialogs']:
        caption = expected.pop(label, None)
        require(caption is not None, f'unexpected or duplicate dialog: {label}')
        if app == 'Dreamhild' and caption.startswith('Prompt'):
            title = title.partition(' · ')[0]
        require(title == caption, f'wrong dialog title for {label}: {title}')
        require(closed is True and inside(bounds,row['work']), f'dialog failed: {label}')
        evidence = row['dialog_checks'][label]
        require(evidence['opens'] == 1, f'dialog did not open exactly once: {label}')
        require(evidence['focus'] is True, f'focus lost after {label}')
        require(0 < evidence['seconds'] <= 2, f'no timely response: {label}')
    require(not expected, f'missing dialogs: {sorted(expected)}')
