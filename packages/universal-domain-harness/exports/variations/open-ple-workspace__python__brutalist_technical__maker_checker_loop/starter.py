"""Grid-governed Python entry for OpenPLE Long-Horizon Engineering Harness (Brutalist Technical)."""
import json
from pathlib import Path

def load_grid(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))

if __name__ == '__main__':
    print(json.dumps({'profile': 'open-ple-workspace', 'lang': 'python', 'style': 'brutalist_technical', 'provenance_tag': 'modeled'}))
