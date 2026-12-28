"""Mutation controls against the reviewed snapshot, without editing tracked files."""
from copy import deepcopy
import json
from inventory import LOCK, snapshot, verify

expected = json.loads(LOCK.read_text())
actual = snapshot()
verify(expected, actual)
for label, section, key, replacement in (
    ('new rule', 'files', 'hbci/hbci_runtime/new.py', 'new'),
    ('changed implementation', 'files', 'hbci/hbci_runtime/observer.c', 'changed'),
    ('new consumer', 'consumers', 'M01', ['new']),
    ('removed rule', 'consumers', 'M01', None),
    ('tampered inventory', 'files', '80a-80e-authority/rules.json', 'changed'),
    ('expired exception', 'expiry', 'S01', '80D'),
):
    trial = deepcopy(actual)
    if replacement is None:
        del trial[section][key]
    else:
        trial[section][key] = replacement
    try:
        verify(expected, trial)
    except ValueError:
        print('rejected', label)
    else:
        raise AssertionError(label)
try:
    verify(expected, actual, '81')
except ValueError:
    print('rejected post-deadline operational use')
else:
    raise AssertionError('deadline')
