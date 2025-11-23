import json
from typing import Dict

DB_FILE = "database.json"

def read_db() -> Dict[str, Dict]:
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def write_db(db: Dict[str, Dict]):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)
