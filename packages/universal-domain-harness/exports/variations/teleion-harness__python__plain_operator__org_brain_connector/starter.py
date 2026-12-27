"""Grid-governed Python entry for TeleionLabs Harness (Plain Operator (SMB Friendly))."""
import json
from pathlib import Path

def load_grid(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))

if __name__ == '__main__':
    print(json.dumps({'profile': 'teleion-harness', 'lang': 'python', 'style': 'plain_operator', 'provenance_tag': 'modeled'}))
