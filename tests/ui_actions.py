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


def check_actions(app, row):
    lang = row['lang']
    index = ('de', 'en').index(lang)
    label, bounds, changed, remaining = row['hover']
    require(label == HOVER[app][index], f'wrong hover target: {label}')
    require(inside(bounds, row['frame']) and row['hit'] is True, 'pointer missed control')
    width, height = bounds[2]-bounds[0], bounds[3]-bounds[1]
    require(changed and inside(changed, (0,0,width,height)), 'missing hover response')
    require(remaining is None, 'hover did not clear inside control')
    require(row['nav'][0] == [True]*4 and row['nav'][1], 'no visible keyboard navigation')
    require(row['frame'] == row['restored'], 'window did not restore its bounds')
    require(row['menus'] and len(row['menus']) == row['expected_menus'], 'missing menu action')
    require(len({m[0] for m in row['menus']}) == len(row['menus']), 'duplicate menu action')
    if app in HELP:
        require(row['help'][0] == HELP[app][index], 'wrong F1 language or title')
        require(row['help_return'] is True and row['help_focus'] is True, 'lost F1 focus')
    expected = required_dialogs(app,lang)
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
