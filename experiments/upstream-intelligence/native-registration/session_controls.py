"""Falsify the lab transcript against fixture expectations. Never import a VM session."""
from hashlib import sha256
from pathlib import Path
import sys

d = Path(sys.argv[1])
manifest = (d/'tools.log').read_text().splitlines()
area = d/'tools'
cases = [('debug', 'OCHRE', 'Ochre', 'O'), ('flip', 'INDIGO', 'Indigo', 'I')]
for build, symbol, entry, output in cases:
    binary = area/build
    fingerprint, = [l.split()[0] for l in manifest if l.endswith('  '+str(binary))]
    for mode in ('skip','create','run'):
        lines = (area/f'{build}.{mode}').read_text().splitlines()
        expected = [] if mode=='skip' else ['installed PEBBLE MARK '+symbol]
        if mode=='run':
            expected.append('entered-'+entry)

        def matches(product, records):
            if sha256(product.read_bytes()).hexdigest()!=fingerprint or not records:
                return False
            actual = [s for s in records if s.startswith(('installed PEBBLE ', 'installed MIST ', 'entered-'))]
            return (actual==expected and records[-1].endswith(' exited normally]') and
                    records[-1].startswith((output if mode=='run' else '')+'[Inferior '))

        assert matches(binary,lines)
        assert not matches(binary,lines[:-1])
        assert not matches(area/('debug' if build=='flip' else 'flip'),lines)
        if mode=='run':
            assert not matches(binary,[s for s in lines if not s.startswith('entered-')])
            assert lines[-3:-1]==expected
            assert not matches(binary,lines[:-3]+list(reversed(expected))+lines[-1:])
        print(build,mode,'control ok, rejected',4 if mode=='run' else 2)
