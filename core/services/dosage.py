import pandas as pd
from pathlib import Path
from django.conf import settings

# Load age-based dosage
DOS = pd.read_csv(Path(settings.DATA_DIR) / "dosage_guidelines.csv")
# columns: drug_name,age_min,age_max,recommended_dose,unit,frequency,max_daily_dose,notes,source

# Load health condition adjustments
HC = pd.read_csv(Path(settings.DATA_DIR) / "health_conditions.csv")
# columns: drug_name,health_condition,recommended_dose,unit,frequency,max_daily_dose,notes,source

def recommend_for_age(drug_name: str, age: int, health_condition: str = None):
    """
    Returns a dict with dosage recommendation based on age and optional health condition.
    """
    drug_lower = drug_name.lower()
    hc_lower = health_condition.lower() if health_condition else None

    # First, check health condition overrides
    if hc_lower:
        df_hc = HC[HC["drug_name"].str.lower() == drug_lower]
        df_hc = df_hc[df_hc["health_condition"].str.lower().str.contains(hc_lower)]
        if not df_hc.empty:
            row = df_hc.iloc[0].to_dict()
            return {
                "recommended_dose": f"{row['recommended_dose']} {row['unit']}",
                "frequency": row["frequency"],
                "max_daily_dose": row["max_daily_dose"],
                "notes": row.get("notes", ""),
                "source": row.get("source", ""),
            }

    # Fallback to age-based dosage
    df = DOS[DOS["drug_name"].str.lower() == drug_lower]
    df = df[(df["age_min"] <= age) & (df["age_max"] >= age)]
    if df.empty:
        return None

    row = df.iloc[0].to_dict()
    return {
        "recommended_dose": f"{row['recommended_dose']} {row['unit']}",
        "frequency": row["frequency"],
        "max_daily_dose": row["max_daily_dose"],
        "notes": row.get("notes", ""),
        "source": row.get("source", ""),
    }
