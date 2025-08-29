import requests
from django.conf import settings

BASE = settings.OPENFDA_BASE.rstrip("/")
TIMEOUT = settings.OPENFDA_TIMEOUT

def _get(path, params=None):
    url = f"{BASE}{path}"
    r = requests.get(url, params=params or {}, timeout=TIMEOUT)
    if r.status_code == 200:
        return r.json()
    return {}

def find_labels_by_generic(generic_name: str, limit: int = 1):
    """
    Pulls basic NDA/label text; used to show supportive info.
    NOTE: openFDA is not a structured interaction API. We use it as corroborative info.
    """
    q = f"openfda.generic_name:{generic_name}"
    return _get("/drug/label.json", {"search": q, "limit": limit}).get("results", [])
