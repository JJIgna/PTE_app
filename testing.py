from pathlib import Path
import json

p = Path("./results/results.json")

with p.open(encoding='UTF8') as file:
    content = json.load(file)

print(content)