"""Localizers only. No execution or interpretation of recipes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'hbci/hbci_runtime'))
import inventory

for row in inventory.scan(Path.cwd())['descriptors']:
    if row['type'] == 'hbp':
        path = Path(row['path'])
        refs = [s.strip() for s in path.read_text().splitlines() if '.prg' in s.lower()]
        print(path, len(list(path.parent.glob('*.prg'))), len(refs),
              sum((path.parent / s).is_file() for s in refs), sep='\t')
