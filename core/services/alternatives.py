# import pandas as pd
# from pathlib import Path
# from django.conf import settings
# from sentence_transformers import SentenceTransformer, util

# ALT = pd.read_csv(Path(settings.DATA_DIR) / "drug_alternatives.csv")
# # columns: drug_name,alternative_name,reason,therapeutic_class,comment,source

# MODEL = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# def suggest_alternatives(drug_name: str, topk: int = 3, health_condition: str = None):
#     topk = int(topk)  # ensure integer
#     df = ALT[ALT["drug_name"].str.lower() == drug_name.lower()]

#     if health_condition:
#         df = df[df["health_condition"].str.lower() == health_condition.lower()]

#     suggestions = []
#     for _, row in df.iterrows():
#         suggestions.append({
#             "alternative": row["alternative_name"],
#             "reason": row.get("reason", ""),
#             "class": row.get("therapeutic_class", ""),
#             "comment": row.get("comment", ""),
#             "source": row.get("source", ""),
#         })

#     if suggestions:
#         return suggestions[:topk]

#     # fallback to semantic search if no direct matches
#     corpus = ALT["alternative_name"].dropna().unique().tolist()
#     if not corpus:
#         return []
#     q = MODEL.encode([drug_name], convert_to_tensor=True)
#     m = MODEL.encode(corpus, convert_to_tensor=True)
#     sims = util.cos_sim(q, m)[0]
#     idxs = sims.topk(k=min(topk, len(corpus))).indices.tolist()
#     return [{"alternative": corpus[i], "reason": "semantic similar", "class": "", "comment": "", "source": ""} for i in idxs]


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

from core.forms import PrescriptionUploadForm
from core.models import Prescription, PrescriptionItem, AnalysisReport
from core.services import nlp, interactions, dosage, alternatives

# core/services/alternatives.py

import pandas as pd
from pathlib import Path
from django.conf import settings
from sentence_transformers import SentenceTransformer, util

ALT = pd.read_csv(Path(settings.DATA_DIR) / "drug_alternatives.csv")
# columns: drug_name, alternative_name, reason, therapeutic_class, comment, source, health_condition

MODEL = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def suggest_alternatives(drug_name: str, topk=None, health_condition: str = None):
    # Ensure topk is a valid integer
    try:
        topk = int(topk)
    except (TypeError, ValueError):
        topk = 3  # default value

    df = ALT[ALT["drug_name"].str.lower() == drug_name.lower()]

    if health_condition:
        df = df[df["health_condition"].str.lower() == health_condition.lower()]

    suggestions = []
    for _, row in df.iterrows():
        suggestions.append({
            "alternative": row["alternative_name"],
            "reason": row.get("reason", ""),
            "class": row.get("therapeutic_class", ""),
            "comment": row.get("comment", ""),
            "source": row.get("source", ""),
        })

    if suggestions:
        return suggestions[:topk]

    # fallback to semantic search
    corpus = ALT["alternative_name"].dropna().unique().tolist()
    if not corpus:
        return []
    q = MODEL.encode([drug_name], convert_to_tensor=True)
    m = MODEL.encode(corpus, convert_to_tensor=True)
    sims = util.cos_sim(q, m)[0]
    idxs = sims.topk(k=min(topk, len(corpus))).indices.tolist()
    return [{"alternative": corpus[i], "reason": "semantic similar", "class": "", "comment": "", "source": ""} for i in idxs]

@login_required
def doctor_dashboard(request):
    pres = Prescription.objects.filter(doctor=request.user).order_by("-created_at")
    return render(request, "core/doctor_dashboard.html", {"prescriptions": pres})


@login_required
def doctor_upload(request):
    if request.method == "POST":
        form = PrescriptionUploadForm(request.POST, request.FILES)
        if form.is_valid():
            p = Prescription.objects.create(
                doctor=request.user,
                patient_name=form.cleaned_data["patient_name"],
                patient_age=form.cleaned_data["patient_age"],
                health_condition=form.cleaned_data.get("health_condition", ""),
                uploaded_file=form.cleaned_data.get("uploaded_file"),
                free_text=form.cleaned_data.get("free_text", "")
            )

            # Extract text from PDF and free text
            raw = p.free_text or ""
            if p.uploaded_file:
                raw += "\n" + nlp.extract_text_from_pdf(p.uploaded_file.path)

            # Extract drug items (name, dosage, frequency, duration)
            items = nlp.extract_drug_items(raw)
            for it in items:
                PrescriptionItem.objects.create(
                    prescription=p,
                    drug_name=it["drug_name"],
                    dosage=it.get("dosage", ""),
                    frequency=it.get("frequency", ""),
                    duration=it.get("duration", "")
                )

            return redirect("doctor_report_detail", pk=p.id)
    else:
        form = PrescriptionUploadForm()

    return render(request, "core/doctor_upload.html", {"form": form})


@login_required
def doctor_report_detail(request, pk):
    p = get_object_or_404(Prescription, pk=pk, doctor=request.user)

    if not hasattr(p, "report"):
        items = p.items.all()
        drugs = [i.drug_name for i in items]

        # Drug interactions
        inter = interactions.check_interactions(drugs)

        # Dosage recommendations (age + health condition)
        dosage_issues = []
        for i in items:
            rec = dosage.recommend_for_age(i.drug_name, p.patient_age, health_condition=p.health_condition)
            dosage_issues.append({
                "drug": i.drug_name,
                "issue": "" if rec else "No guideline found",
                "suggested": rec
            })

        # Alternative suggestions
        alts = []
        for i in items:
            alt_suggestions = alternatives.suggest_alternatives(
                i.drug_name,
                health_condition=p.health_condition
            )
            alts.append({
                "drug": i.drug_name,
                "alternatives": alt_suggestions
            })

        ok = len(inter) == 0 and all(not d["issue"] for d in dosage_issues)

        AnalysisReport.objects.create(
            prescription=p,
            interactions=inter,
            dosage_issues=dosage_issues,
            alternatives=alts,
            ok=ok
        )

    return render(request, "core/doctor_report_detail.html", {"p": p, "r": p.report})





# --- AJAX / API endpoints for quick extract ---
@csrf_exempt
@require_POST
@login_required
def api_extract(request):
    text = request.POST.get("text", "")
    items = nlp.extract_drug_items(text)
    return JsonResponse({"items": items})


# Optional separate upload/save flow
@login_required
def upload_prescription(request):
    if request.method == "POST" and request.FILES.get("file"):
        file = request.FILES["file"]
        raw_text = nlp.extract_text_from_pdf(file)
        drugs = nlp.extract_drug_items(raw_text)
        return render(request, "prescriptions/review.html", {
            "text": raw_text,
            "drugs": drugs
        })

    return render(request, "prescriptions/upload.html")


@login_required
def save_prescription(request):
    if request.method == "POST":
        drug_names = request.POST.getlist("drug_name")
        dosages = request.POST.getlist("dosage")
        freqs = request.POST.getlist("frequency")
        durations = request.POST.getlist("duration")

        medicines = []
        for i in range(len(drug_names)):
            medicines.append({
                "drug_name": drug_names[i].strip(),
                "dosage": dosages[i].strip(),
                "frequency": freqs[i].strip(),
                "duration": durations[i].strip(),
            })

        # TODO: Save medicines to DB (Prescription, PrescriptionItem)

        return JsonResponse({"status": "success", "medicines": medicines})
