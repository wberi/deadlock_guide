from pathlib import Path

import rdflib
from pyparsing.exceptions import ParseException

graph = rdflib.Graph()
graph.parse("./ontology/deadlock_kb.ttl", format="turtle")

BASE_DIR = Path(__file__).parent
path = BASE_DIR / "queries" / "counter_item_recommendation.rq"

QUERY = path.read_text(encoding="utf-8")

try:
    results = graph.query(QUERY)
    headers = [str(var) for var in results.vars]
    print(" | ".join(headers))
    print("-" * 60)

    rows = list(results)
    for row in rows:
        print(" | ".join(str(row[var]) if row[var] is not None else "None" for var in results.vars))

    print(f"\nTotal rows: {len(rows)}")
except ParseException as e:
    print(f"SPARQL syntax error: {e}")