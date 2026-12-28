"""Laboratory control only. Same installed parser, main, validation and JSON for each question."""
import sys
from pathlib import Path

launcher = Path(sys.argv.pop(1))
sys.path.insert(0, str(launcher.resolve().parent))
import cli

for _ in range(6):
    assert cli.main() == 0
