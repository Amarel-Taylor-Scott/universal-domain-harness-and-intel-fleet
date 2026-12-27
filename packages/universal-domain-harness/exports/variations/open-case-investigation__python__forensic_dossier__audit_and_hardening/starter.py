"""Grid-governed Python entry for OpenCaseInvestigation Harness (Forensic Evidentiary Dossier)."""
import json
from pathlib import Path

def load_grid(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))

if __name__ == '__main__':
    print(json.dumps({'profile': 'open-case-investigation', 'lang': 'python', 'style': 'forensic_dossier', 'provenance_tag': 'modeled'}))
