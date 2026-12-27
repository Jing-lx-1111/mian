from pathlib import Path
import hashlib
import json
import scenarios

entries = scenarios.catalog()
approved = json.loads(Path("approved.json").read_text(encoding="utf-8"))
assert entries.keys() == approved.keys()
for key, entry in entries.items():
    signature = hashlib.sha256(json.dumps(entry, ensure_ascii=False).encode()).hexdigest()
    assert approved[key]["scene"] == signature, key
    labels, bodies = zip(*entry[1])
    assert 3 <= len(labels) <= 8 and len(set(labels)) == len(labels), key
    assert len(set(bodies)) == len(bodies), key
print(len(entries), "entries,", sum(len(x[1]) for x in entries.values()), "prompts")
