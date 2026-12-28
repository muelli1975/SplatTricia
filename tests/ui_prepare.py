from pathlib import Path
import sys
ui=Path(sys.argv[1])
s=ui.read_text('utf-8')
assert s.count('    root._ui_images = []')==1
s=s.replace('    root._ui_images = []','''    root._ui_images = []
    import os
    if os.environ.get("UI04_TEST_EXE") == "1":
        _ui04_probe(root)''')
ui.write_text(s+'\n\n'+Path('tests/ui_probe.py').read_text('utf-8'),encoding='utf-8')
