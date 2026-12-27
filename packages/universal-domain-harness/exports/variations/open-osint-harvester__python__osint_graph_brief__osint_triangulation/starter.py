"""Grid-governed Python entry for OpenOSINTHarvester Harness (OSINT Triangulation and Graph Brief)."""
import json
from pathlib import Path

def load_grid(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))

if __name__ == '__main__':
    print(json.dumps({'profile': 'open-osint-harvester', 'lang': 'python', 'style': 'osint_graph_brief', 'provenance_tag': 'modeled'}))
