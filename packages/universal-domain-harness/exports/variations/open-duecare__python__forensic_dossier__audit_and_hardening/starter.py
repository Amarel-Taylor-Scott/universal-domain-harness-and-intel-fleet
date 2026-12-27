"""Grid-governed Python entry for OpenDueCare Harness (Forensic Evidentiary Dossier)."""
import json
from pathlib import Path

def load_grid(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))

if __name__ == '__main__':
    print(json.dumps({'profile': 'open-duecare', 'lang': 'python', 'style': 'forensic_dossier', 'provenance_tag': 'modeled'}))
