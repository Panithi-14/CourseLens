import requests
from pathlib import Path

URL = "https://regis.reg.kmitl.ac.th/api/"

PARAMS = {
    "function": "get-teach-table-show",
    "level_id": "1",
    "mode": "by_class",
    "selected_year": "2569",
    "selected_semester": "2",
    "selected_faculty": "01",
    "selected_department": "05",
    "selected_curriculum": "06",
    "selected_class_year": "0",
    "search_all_faculty": "false",
    "search_all_department": "false",
    "search_all_curriculum": "false",
    "search_all_branch": "true",
    "search_all_class_year": "true",
}

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "raw" / "registration_2569_2.json"
)

response = requests.get(URL, params=PARAMS, timeout=30)

response.raise_for_status()
print('HTTP Status:',response.status_code)

data = response.json()
if not isinstance(data, list):
    raise ValueError("Expected a JSON array")

print('Number of root objects:',len(data))

OUTPUT_PATH.write_bytes(response.content)

print('Saved to:',OUTPUT_PATH)
print('File size:',OUTPUT_PATH.stat().st_size,'bytes')