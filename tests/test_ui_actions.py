"""Ensure missing actions fail even when the remaining observations look good."""
import unittest
from copy import deepcopy
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ui_actions import CHOICES, HELP, HOVER, check_actions, required_dialogs


def fixture(app,lang):
    i=('de','en').index(lang)
    r=dict(lang=lang,frame=[0,0,800,600],restored=[0,0,800,600],work=[0,0,1024,760],
           hover=[HOVER[app][i],[8,8,90,35],[0,0,82,27],None],hit=True,
           nav=[[True]*4,[31,22,36,26]],dialogs=[],dialog_checks={},client=[10,20,780,560],
           probe=dict(root=[15,25,780,560], fields=[
               ['.a','Menu','Alpha',5,100,[25,45,100,30]],
               ['.b','Menu','Beta',5,100,[25,85,100,30]],
               ['.c','Menu','Hidden',5,100,[25,580,100,30]]]),
           menus=[[0,'Alpha',[20,40,120,70]], [1,'Beta',[20,80,120,110]]],expected_menus=2)
    if app in CHOICES:
        r['expected_menus']=CHOICES[app]
        r['menus']=[]
        r['probe']['fields']=[]
        for n in range(CHOICES[app]):
            path=f'.menu{n}'
            r['probe']['fields'].append([path,'CTkOptionMenu','Alpha',5,100,[25,45,100,30]])
            r['menus'].append(dict(index=n,path=path,hit=True,pointer=True,focus=True,closed=True,
                                   enabled=True,unchanged=True,bounds=[20,40,120,70],
                                   popup=[20,70,150,100],options=['Alpha'],shown=['Alpha']))
    if app in HELP:
        r.update(help=[HELP[app][i],[20,30,640,480],96],help_focus=True,help_return=True)
    for label,title in required_dialogs(app,lang).items():
        r['dialogs'].append([label,title,[12,12,660,420],True])
        r['dialog_checks'][label]=dict(opens=1,focus=True,seconds=.21)
    return r


class OfflineReference(unittest.TestCase):
    def test_pinned_standard_and_module(self):
        from hashlib import sha1, sha256
        root = Path(__file__).resolve().parents[1]
        note = (root / "GUI_STANDARD.md").read_text(encoding="utf-8")
        name = "docs/standards/Gestaltungs-und-Bedienstandard_0.16.md"
        source = "https://github.com/muelli1975/StereoFine/blob/060ee5e1677ed317729d65e1031acb5b30dd6a02/" + name
        blob = "67c0f1cac839bb91fe1c5fbdf71b2ceb6565b229"
        for token in ("(" + name + ")", source, blob):
            self.assertIn(token, note)
        self.assertEqual(list((root / "docs/standards").glob("Gestaltungs-und-Bedienstandard_*.md")),
                         [root / name])
        retired = "DESIGN_STANDARD_STEREOTOOLS.txt"
        self.assertFalse((root / retired).exists())
        self.assertNotIn(retired, note)
        instructions = root / "AGENTS.md"
        if instructions.is_file():
            self.assertNotIn(retired, instructions.read_text(encoding="utf-8"))
        data = (root / name).read_bytes().replace(b"\r\n", b"\n")
        header = b"blob %d\0" % len(data)
        self.assertEqual(sha1(header + data).hexdigest(), blob)
        for token in ("Fassung 0.16", "### Status und Fortschritt", "Variante A · Kompakt", "Variante B · Volle Breite",
                      "### Rückmeldung direkt am Auslöser", "### Kante einzeiliger Eingaben", "### Paketinhalt und Bereinigung", "### Startgeschwindigkeit und Bedienbarkeit", "### Tooltips", "#858585", "2 px Eckenradius",
                      "### Abbruch und Leerlauf", "96 × 28", "### Kästchen und verzweigte Listen"):
            self.assertIn(token, data.decode("utf-8"))
        module = (root / "src/splattricia/ui_standard.py").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(sha256(module).hexdigest(),
                         "085ad657cc9ffccc11a06e4f4af872efc33401c5051c12adf4591c6847c8f5a8")


class RequiredActions(unittest.TestCase):
    def test_hover_and_navigation_failures(self):
        for app in HOVER:
            for lang in ('de','en'):
                r=fixture(app,lang)
                check_actions(app,r)
                for bad in (dict(hit=False),dict(menus=[]),dict(nav=[[True]*4,None]),
                            dict(hover=[r['hover'][0],[-10,0,4,30],[0,0,1,1],None]),
                            dict(hover=r['hover'][:2]+[None,None]),
                            dict(hover=r['hover'][:3]+[[0,0,1,1]])):
                    with self.subTest(app=app,lang=lang,case=bad), self.assertRaises(ValueError):
                        check_actions(app,{**r,**bad})
                if app in HELP:
                    with self.assertRaises(ValueError):
                        check_actions(app,dict(r,help_focus=False))

    def test_missing_and_invalid_dialogs(self):
        for app in ('Scalerina','Dreamhild','RestoRenate','TransCora'):
            for lang in ('de','en'):
                row=fixture(app,lang)
                for i,dialog in enumerate(row['dialogs']):
                    for case in ('missing','language','duplicate','position','focus','opens','seconds'):
                        r=deepcopy(row)
                        if case=='missing': r['dialogs'].pop(i)
                        elif case=='language': r['dialogs'][i][1]='?'
                        elif case=='duplicate': r['dialogs'].append(dialog)
                        elif case=='position': r['dialogs'][i][2][0]=-1
                        else: r['dialog_checks'][dialog[0]][case]={'focus':False,'opens':2,'seconds':3}[case]
                        with self.subTest(app=app,lang=lang,dialog=i,case=case), self.assertRaises(ValueError):
                            check_actions(app,r)

    def test_require_observed_map(self):
        for app in ("Dreamhild","TransCora","Scalerina","RestoRenate"):
            row=fixture(app,"en")
            self.assertTrue(row["dialog_checks"])
            for state in row["dialog_checks"].values():
                state["opens"]=None
            with self.assertRaises(ValueError):
                check_actions(app,row)

    def test_click_evidence_must_match_the_probe(self):
        app = "Freeda"
        row = fixture(app, "de")
        check_actions(app, row)
        first, second = row['menus']
        for bad in (dict(menus=[first], expected_menus=1),
                    dict(menus=[first, first]), dict(menus=[first, [2, *second[1:]]]),
                    dict(menus=[first, [1, 'Alpha', second[2]]]),
                    dict(menus=[first, [1, 'Beta', first[2]]]),
                    dict(help=[row['help'][0], [-4, 0, 40, 50], 96]),
                    dict(dialog_checks={'unused': {}}),
                    dict(nav=[[True] * 4, [950, 693, 960, 704]]),
                    dict(nav=[[True] * 4, [9, 20, 17, 26]]),
                    dict(nav=[[True] * 4, [1, 1, 1, 1]])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check_actions(app, dict(row, **bad))
        # A clipped field is not clickable. Recompute target pixels at 150 percent.
        row['work'] = row['frame'] = row['restored'] = [0, 0, 1400, 1000]
        row['client'] = [10, 20, 1170, 840]
        row['menus'] = [[0, 'Alpha', (25, 50, 175, 95)], [1, 'Beta', (25, 110, 175, 155)]]
        check_actions(app, row)

    def test_menu_requires_hit_popup_contents_and_return(self):
        for app in CHOICES:
            row = fixture(app,'en')
            check_actions(app,row)
            for key,value in (('pointer',False),('hit',False),('path','.wrong'),('index',-1),
                              ('popup',[20,300,150,330]),('popup',[20,2,150,23]),
                              ('popup',None),('popup',[5,710,200,772]),('shown',['wrong']),
                              ('enabled',False),('focus',False),('closed',False),('unchanged',False)):
                bad=deepcopy(row)
                bad['menus'][-1][key]=value
                with self.subTest(app=app,key=key),self.assertRaises(ValueError):
                    check_actions(app,bad)

    def test_catalog(self):
        self.assertEqual(len(HOVER),11)
        self.assertIn('Queue …',required_dialogs('Dreamhild','en'))
        self.assertIn('Warteschlange …',required_dialogs('Dreamhild','de'))
        self.assertIn('Download models …',required_dialogs('Scalerina','en'))


if __name__=='__main__':
    unittest.main()
