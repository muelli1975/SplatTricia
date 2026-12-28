"""Add read-only diagnostics in the CI workspace, keeping the pinned adapters intact."""
from pathlib import Path
import ast,sys
folder=Path(sys.argv[1]).parent
app=next(p for p in (folder/'gui.py',folder/'app.py',folder/'window.py')
         if p.is_file() and 'ui.install(' in p.read_text('utf-8'))
s=app.read_text(encoding='utf-8')
tree=ast.parse(s)
install,=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and ast.unparse(n.func)=='ui.install']
anchor=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.lineno<install.lineno<=n.end_lineno)
lines=s.splitlines(keepends=True)
lines.insert(install.end_lineno,'        import os as _ui_os\n        if _ui_os.environ.get("UI04_TEST_EXE") == "1":\n            _ui04_probe('+ast.unparse(install.args[0])+')\n')
lines.insert(min([anchor.lineno]+[x.lineno for x in anchor.decorator_list])-1,Path('tests/ui_probe.py').read_text('utf-8')+'\n\n')
s=''.join(lines)
compile(s,str(app),'exec')
app.write_text(s,encoding='utf-8')
