"""Repeat the exact questions against the failed suites' installed indexes."""
import json
from pathlib import Path
import subprocess
import sys

d = Path(sys.argv[1])


def query(area, project, profile, *args):
    return json.loads(subprocess.check_output([area/'prefix/bin/hbci','--state-dir',area/'state',
                                              '--project',project,'--profile',profile,*args]))


unit = 'src/rtl/tgetlist.prg'
classes = query(d/'regression',Path.cwd(),'core','classes','--unit',unit)
assert classes['observed'] == 0 and classes['first_missing'] == 'authority.class_registration'
print('193 classes',classes['observed'],classes['first_missing'])
area = d/'runtime_link'
messages = query(area,area/'project','runtime','messages','--unit','classes.prg','--name','RESULT',
                 '--project-candidates','--candidate-limit','1')
assert messages['rows'] and all(m['next_candidate_offset'] is None and m['member_candidates'] == []
                                for m in messages['rows'])
print('139 messages',messages['observed'],[(r['next_candidate_offset'],r['member_candidates'])
                                         for r in messages['rows']])
questions = json.loads((d/'adoption.json').read_text())['questions']
assert len(questions) == 12
failed, = [q for q in questions if q['result'] != 'matched']
assert 'GetReadVar' in failed['question']
assert json.loads(failed['reply'])['first_missing'] == classes['first_missing']
static = json.loads((d/'static.json').read_text())
for profile in ('default','declarations'):
    print(profile,static[profile]['on']['events'])
print('adoption',len(questions)-1,len(questions),failed['question'])
