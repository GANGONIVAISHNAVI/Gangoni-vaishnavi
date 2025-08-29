import pandas as pd
from pathlib import Path
from django.conf import settings
from rapidfuzz import process, fuzz
from .openfda import find_labels_by_generic

DATA_DIR = settings.DATA_DIR
INTERACTIONS = pd.read_csv(Path(DATA_DIR) / "drug_interactions.csv")  # columns: drug_a,drug_b,severity,mechanism,clinical_management,source
SYN = pd.read_csv(Path(DATA_DIR) / "drug_synonyms.csv")               # columns: canonical_name,synonym



def canonical(name: str) -> str:
    row = SYN[SYN["synonym"].str.lower() == name.lower()]
    if not row.empty:
        return row["canonical_name"].iloc[0]
    return name

def _match(drug: str, universe):
    m, score, _ = process.extractOne(drug, universe, scorer=fuzz.token_set_ratio)
    return m if score >= 85 else drug

def check_interactions(drug_list):
    canon = [canonical(d) for d in drug_list]
    known = set(list(INTERACTIONS["drug_a"].unique()) + list(INTERACTIONS["drug_b"].unique()))
    mapped = [_match(d, list(known)) for d in canon]

    results = []
    for i in range(len(mapped)):
        for j in range(i+1, len(mapped)):
            a, b = mapped[i], mapped[j]
            hits = INTERACTIONS[((INTERACTIONS["drug_a"] == a) & (INTERACTIONS["drug_b"] == b)) |
                                ((INTERACTIONS["drug_a"] == b) & (INTERACTIONS["drug_b"] == a))]
            for _, row in hits.iterrows():
                # pull label snippets for context (free)
                ev_a = find_labels_by_generic(a, limit=1)
                ev_b = find_labels_by_generic(b, limit=1)
                results.append({
                    "drug_a": a,
                    "drug_b": b,
                    "severity": row.get("severity", "unknown"),
                    "mechanism": row.get("mechanism", ""),
                    "clinical_management": row.get("clinical_management", ""),
                    "source": row.get("source", "csv"),
                    "evidence": [
                        {"title": f"{a} label", "text": (ev_a[0].get("indications_and_usage", [""])[0] if ev_a else "")[:400]},
                        {"title": f"{b} label", "text": (ev_b[0].get("indications_and_usage", [""])[0] if ev_b else "")[:400]},
                    ]
                })
    return results
