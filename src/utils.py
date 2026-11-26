import re
from pathlib import Path

BASE_URL = "http://localhost:11434/v1"

MAX_ATTEMPTS = 3 #number of times the llm can try generating query
QUERY_LIMIT = 50 #limit of query results so llm can deal with large result pool

BASE_DIR = Path(__file__).parent

#load text from file
def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")

#source: https://stackoverflow.com/questions/29916065/how-to-do-camelcase-split-in-python
#split camel case strings
def camel_case_split(identifier):
    matches = re.finditer('.+?(?:(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|$)', identifier)
    return " ".join(m.group(0) for m in matches)