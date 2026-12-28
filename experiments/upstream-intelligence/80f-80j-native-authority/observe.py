"""Private v1 ST transport. No opcode interpretation, no project queries."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'61-65-effects'))
from isolated import limits


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def decode(lines, session, artifact):
    frames = [('0', None)]
    sites = []
    rows = []
    for n, line in enumerate(lines, 1):
        version, sid, product, seq, frame, tag, *args = line.split()
        if [version, sid, product, seq] != ['v1', session, artifact, str(n)]:
            raise ValueError('identity or sequence')
        if tag == 'enter':
            if args[0] != frames[-1][0]:
                raise ValueError('parent')
            frames.append((frame, args[1]))
        if frame != frames[-1][0]:
            raise ValueError('frame')
        if tag == 'leave' and frames.pop()[1] != args[0]:
            raise ValueError('state')
        if tag == 'before':
            sites.append((frame, args[0]))
        if tag == 'after' and (not sites or sites.pop() != (frame, args[0])):
            raise ValueError('operation')
        rows.append((n, frame, tag, args))
    if (sites or len(frames) != 1 or not rows or rows[0][2:] != ('start', ['ST'])
            or rows[-1][2:] != ('end', ['0'])):
        raise ValueError('incomplete')
    return rows


def observe(product, enabled):
    session, artifact = uuid.uuid4().hex, digest(product)
    command = ['unshare', '-Urn', 'bwrap', '--unshare-pid', '--die-with-parent',
               '--ro-bind', '/usr/lib', '/usr/lib', '--ro-bind', '/usr/lib64', '/usr/lib64',
               '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
               '--ro-bind', product, '/fixture', '--tmpfs', '/work', '--chdir', '/work',
               '--', '/fixture']
    proc = subprocess.run(command, env=dict(PATH=os.defpath, LC_ALL='C', HOME='/work', TMPDIR='/work',
                          SESSION=session, PRODUCT=artifact), capture_output=True, stdin=subprocess.DEVNULL,
                          timeout=10, preexec_fn=limits)
    assert proc.returncode == 0 and digest(product) == artifact, (proc.stdout[:200], proc.stderr[-500:])
    meta = dict(session=session, product=artifact, stdout=proc.stdout.decode(), bytes=len(proc.stderr),
                stream=sha256(proc.stderr).hexdigest())
    if not enabled:
        assert not proc.stderr
        return meta, []
    lines = proc.stderr.decode().splitlines()
    rows = decode(lines, session, artifact)
    meta['events'] = len(rows)
    rejected = []
    for key, trial in {
        'empty': [], 'truncated': lines[:-1], 'loss': lines[:3]+lines[4:],
        'duplicate': lines[:3]+lines[2:], 'order': lines[:2]+lines[2:4][::-1]+lines[4:],
        'session': [lines[0].replace(session, uuid.uuid4().hex), *lines[1:]],
        'product': [lines[0].replace(artifact, 'other'), *lines[1:]],
        'obsolete': [lines[0].replace('v1 ', 'v0 '), *lines[1:]]
    }.items():
        try:
            decode(trial, session, artifact)
        except ValueError:
            rejected.append(key)
        else:
            raise AssertionError(key)
    meta['rejected'] = rejected
    return meta, rows
