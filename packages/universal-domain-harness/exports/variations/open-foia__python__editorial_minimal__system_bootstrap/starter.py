"""Grid-governed Python entry for OpenFOIA Public Records Harness (Editorial Minimal)."""
import json
from pathlib import Path

def load_grid(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))

if __name__ == '__main__':
    print(json.dumps({'profile': 'open-foia', 'lang': 'python', 'style': 'editorial_minimal', 'provenance_tag': 'modeled'}))
