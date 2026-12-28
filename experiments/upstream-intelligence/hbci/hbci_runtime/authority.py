"""Private build artifacts derived from the exact compiler inputs."""
import ctypes
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from build import OFFICIAL, OBSERVER_ABI


@lru_cache(maxsize=1)
def load():
    root = Path(__file__).resolve().parent / 'build'
    manifest = json.loads((root/'build.json').read_text())
    library = root/'authority.so'
    values = manifest['constants']
    if (sha256(json.dumps(values, sort_keys=True).encode()).hexdigest() != manifest['constants_sha256']
            or manifest['base'] != OFFICIAL or manifest['observer_abi'] != OBSERVER_ABI
            or sha256(library.read_bytes()).hexdigest() != manifest['authority_sha256']):
        raise ValueError('autoridade nativa incompatível')
    keyword = ctypes.CDLL(str(library)).hbci_keyword
    keyword.argtypes = [ctypes.c_char_p]
    keyword.restype = None
    return keyword, manifest['constants']


def spelling(value):
    if not value or b'\0' in value:
        return value
    buffer = ctypes.create_string_buffer(value)
    load()[0](buffer)
    return buffer.value


def selector(value):
    raw = value.encode()
    projected = spelling(raw)
    if len(projected) != len(raw):
        raise ValueError("seletor truncado pelo PP, use uma identidade ou grafia emitida")
    return projected.decode()


def constant(name):
    return load()[1][name]
