import unittest, re, sys, subprocess
from unittest.mock import patch
from pathlib import Path
from preflight import route, probe

class Tests(unittest.TestCase):
    def test_unknown(self):
        with patch('preflight.run') as run:
            self.assertFalse(probe('unknown')['tested'])
            run.assert_not_called()
    def test_missing(self):
        with patch('preflight.shutil.which',return_value=None):
            self.assertEqual(probe('cloud')['next_step'],'try_managed_tools')
            self.assertEqual(probe('local')['next_step'],'report_missing_tools')
    def test_ready(self):
        for host in ('local','cloud'):
            self.assertEqual(route(host,True,True),host+'_toolchain_ready')
    def test_partial(self):
        self.assertEqual(route('local',True,False),'report_missing_tools')
        self.assertEqual(route('cloud',False,True),'try_managed_tools')
    def test_interview(self):
        s=(Path(__file__).resolve().parents[1] / 'references/direction.md').read_text(encoding='utf8').split('## Interview gate')[1].split('Stop here')[0]
        self.assertEqual(re.findall(r'^(\d+)\. ',s,re.M),list(map(str,range(1,11))))
        self.assertEqual(s.count('?'),10)

import kimframe as k, tempfile, json
class FilmTests(unittest.TestCase):
    def setUp(self):
        self.p=json.loads((k.ROOT.parent/'references/example.json').read_text(encoding='utf8'))
    def test_gate(self):
        self.p['answers'].pop()
        with self.assertRaises(ValueError): k.validate(self.p)
    def test_duration(self):
        self.p['total_frames']+=1
        with self.assertRaises(ValueError): k.validate(self.p)
    def test_unknown_body(self):
        self.p['shots'][0]['motion']['typo']=[]
        with self.assertRaises(ValueError): k.validate(self.p)
    def test_plan(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'out'
            k.build(self.p,path,True,demo=True)
            self.assertTrue((path/'camera.json').exists())
            self.assertTrue((path/'script.txt').exists())
            self.assertFalse((path/'preview.mp4').exists())
    def test_render(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'out'
            self.p['size']=[72,128]
            self.p['total_frames']=8
            for s in self.p['shots']: s['frames']=4
            from test_intake import answered
            brief=answered(Path(t)/"brief", self.p)
            k.build(self.p,path,brief=brief)
            self.assertTrue((path/'preview.mp4').stat().st_size)
            subprocess.run([sys.executable,'-B',str(path/'camera.py'),'previs',str(path/'film.json'),
                            str(path.parent/'repeated')],cwd=t,check=True)
            self.assertEqual((path/'camera.json').read_bytes(),
                             (path.parent/'repeated/camera.json').read_bytes())
    def test_fractional_millisecond_shots(self):
        # 13 frames at 30 fps is 433.33 ms. A clip duration rounded to 433 ms shifts the next shot.
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'out'
            self.p.update(size=[64,64],fps=30,total_frames=17)
            for s,n in zip(self.p['shots'],(13,4)): s['frames']=n
            from test_intake import answered
            brief=answered(Path(t)/"brief", self.p)
            k.build(self.p,path,brief=brief)
            k.media.verify(path/'preview.mp4',[64,64],17,30,False)

class ArtTests(unittest.TestCase):
    def setUp(self):
        self.p=json.loads((k.ROOT.parent/'references/keeper.json').read_text(encoding='utf8'))
        self.actor=self.p['shots'][1]['stage']['players']['mina']
    def test_wardrobe(self):
        self.p['art']['cast']['mina']['looks']['day']='white shirt'
        self.actor['look']='day'
        with self.assertRaises(ValueError): k.art.compile_art(self.p)
        self.actor['change_reason']='The next morning'
        k.art.compile_art(self.p)
    def test_expression(self):
        self.actor['beats'][0]['face']='wait'
        with self.assertRaises(ValueError): k.art.compile_art(self.p)
    def test_frames(self):
        self.actor['beats'][1]['frame']=96
        with self.assertRaises(ValueError): k.art.compile_art(self.p)
    def test_unknown_set(self):
        self.p['shots'][0]['stage']['set']='pier'
        with self.assertRaises(ValueError): k.art.compile_art(self.p)
    def test_bundle(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'artfilm'
            k.build(self.p,path,True,demo=True)
            folder=path/'shot-02'
            self.assertEqual(len(list((path/'art').glob('*.txt'))),7)
            self.assertIn('1.500s',(folder/'prompt.txt').read_text(encoding='utf8'))
            self.assertIn('copper pin',(folder/'prompt.txt').read_text(encoding='utf8'))
            self.assertIn('cast-mina', json.loads((folder/'references.json').read_text(encoding='utf8')))
