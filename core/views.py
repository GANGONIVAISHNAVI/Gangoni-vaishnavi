from django.shortcuts import render
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

#from core.decorators import role_required

from .forms import LoginForm, PrescriptionUploadForm, SignupForm,PrescriptionItem
from .models import Prescription, PrescriptionItem, AnalysisReport, Profile
from .services import nlp, interactions, dosage, alternatives

@login_required
#@role_required(["doctor"])
def doctor_dashboard(request):
    prescriptions = (
        Prescription.objects.filter(doctor=request.user)
        .select_related("patient_user", "report")
        .prefetch_related("items")
        .order_by("-created_at")
    )

    # Group prescriptions by patient
    patients = {}
    for p in prescriptions:
        patient_id = p.patient_user.id if p.patient_user else f"name_{p.patient_name}"
        if patient_id not in patients:
            patients[patient_id] = {
                "patient_name": p.patient_name,
                "patient_age": p.patient_age,
                "prescriptions": []
            }
        patients[patient_id]["prescriptions"].append({
            "prescription": p,
            "report": getattr(p, "report", None)
        })

    return render(request, "core/doctor_dashboard.html", {"patients": patients.values()})


@login_required
# def doctor_upload(request):
#     if request.method == "POST":
#         form = PrescriptionUploadForm(request.POST, request.FILES)
#         if form.is_valid():
#             p = Prescription.objects.create(
#                 doctor=request.user,
#                 patient_name=form.cleaned_data["patient_name"],
#                 patient_age=form.cleaned_data["patient_age"],
#                 health_condition=form.cleaned_data.get("health_condition", ""),
#                 uploaded_file=form.cleaned_data.get("uploaded_file"),
#                 free_text=form.cleaned_data.get("free_text", "")
#             )

#             # Collect raw text (free text + file text via auto-detect OCR/NLP)
#             raw = p.free_text or ""
#             if p.uploaded_file:
#                 raw += "\n" + nlp.extract_text(p.uploaded_file.path)

#             # Extract structured drug items (with regex + NER fallback)
#             items = nlp.extract_drug_items(raw)
#             for it in items:
#                 PrescriptionItem.objects.create(
#                     prescription=p,
#                     drug_name=it["drug_name"],
#                     dosage=it.get("dosage", ""),
#                     frequency=it.get("frequency", ""),
#                     duration=it.get("duration", "")
#                 )

#             return redirect("doctor_report_detail", pk=p.id)
#     else:
#         form = PrescriptionUploadForm()

#     return render(request, "core/doctor_upload.html", {"form": form})

#UPDATED AUTO CREATES THE PATIENT ACCOUNT

def doctor_upload(request):
    if request.method == "POST":
        form = PrescriptionUploadForm(request.POST, request.FILES)
        if form.is_valid():
            patient_name = form.cleaned_data["patient_name"]
            patient_age = form.cleaned_data["patient_age"]
            health_condition = form.cleaned_data.get("health_condition", "")

            # --- Auto-create patient account ---
            username = patient_name.lower().replace(" ", "_")
            default_password = "patient123"  # (you can generate random password & send via email/SMS)

            patient_user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": patient_name,
                    "password": make_password(default_password),
                },
            )

            if created:
                # create profile with role = patient
                Profile.objects.create(user=patient_user, role="patient", age=patient_age)

            # --- Create prescription ---
            p = Prescription.objects.create(
                doctor=request.user,
                patient_user=patient_user,   # 👈 Link directly to user instead of only name
                patient_name=patient_name,
                patient_age=patient_age,
                health_condition=health_condition,
                uploaded_file=form.cleaned_data.get("uploaded_file"),
                free_text=form.cleaned_data.get("free_text", "")
            )

            # Collect raw text (free text + OCR)
            raw = p.free_text or ""
            if p.uploaded_file:
                raw += "\n" + nlp.extract_text(p.uploaded_file.path)

            # Extract structured drug items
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


# @login_required
# # views.py
# def doctor_upload(request):
#     if request.method == "POST":
#         form = PrescriptionUploadForm(request.POST, request.FILES)
#         if form.is_valid():
#             p = Prescription.objects.create(
#                 doctor=request.user,
#                 patient_name=form.cleaned_data["patient_name"],
#                 patient_age=form.cleaned_data["patient_age"],
#                 health_condition=form.cleaned_data.get("health_condition", ""),
#                 uploaded_file=form.cleaned_data.get("uploaded_file"),
#                 free_text=form.cleaned_data.get("free_text", "")
#             )

#             raw = p.free_text or ""
#             if p.uploaded_file:
#                 raw += "\n" + nlp.extract_text_from_pdf(p.uploaded_file.path)

#             items = nlp.extract_drug_items(raw)
#             for it in items:
#                 PrescriptionItem.objects.create(
#                     prescription=p,
#                     drug_name=it["drug_name"],
#                     dosage=it.get("dosage", ""),
#                     frequency=it.get("frequency", ""),
#                     duration=it.get("duration", "")
#                 )

#             return redirect("doctor_report_detail", pk=p.id)
#     else:
#         form = PrescriptionUploadForm()

#     return render(request, "core/doctor_upload.html", {"form": form})



# def doctor_upload(request):
#     if request.method == "POST":
#         form = PrescriptionUploadForm(request.POST, request.FILES)
#         if form.is_valid():
#             p = Prescription.objects.create(
#                 doctor=request.user,
#                 patient_name=form.cleaned_data["patient_name"],
#                 patient_age=form.cleaned_data["patient_age"],
#                 uploaded_file=form.cleaned_data.get("uploaded_file"),
#                 free_text=form.cleaned_data.get("free_text", ""),
#             )
#             raw = p.free_text or ""
#             if p.uploaded_file:
#                 raw += "\n" + nlp.extract_text_from_pdf(p.uploaded_file.path)

#             items = nlp.extract_drug_items(raw)
#             for it in items:
#                 PrescriptionItem.objects.create(
#                     prescription=p,
#                     drug_name=it["drug_name"],
#                     dosage=it.get("dosage", ""),
#                     frequency=it.get("frequency", ""),
#                     duration=it.get("duration", ""),
#                 )
#             return redirect("doctor_report_detail", pk=p.id)
#     else:
#         form = PrescriptionUploadForm()
#     return render(request, "core/doctor_upload.html", {"form": form})

@login_required
def doctor_report_detail(request, pk):
    p = get_object_or_404(Prescription, pk=pk, doctor=request.user)

    if not hasattr(p, "report"):
        items = p.items.all()
        drugs = [i.drug_name for i in items]

        # Check drug interactions
        inter = interactions.check_interactions(drugs)

        # Check dosage issues (consider patient_age and health_condition)
        dosage_issues = []
        for i in p.items.all():
            rec = dosage.recommend_for_age(
                i.drug_name, 
                p.patient_age, 
                health_condition=p.health_condition
            )
            dosage_issues.append({
                "drug": i.drug_name,
                "issue": "" if rec else "No guideline found",
                "suggested": rec
            })


        # Suggest alternatives
        alts = [{"drug": i.drug_name, "alternatives": alternatives.suggest_alternatives(i.drug_name, p.health_condition)} for i in items]

        ok = len(inter) == 0 and all(not d["issue"] for d in dosage_issues)

        AnalysisReport.objects.create(
            prescription=p,
            interactions=inter,
            dosage_issues=dosage_issues,
            alternatives=alts,
            ok=ok
        )

    return render(request, "core/doctor_report_detail.html", {"p": p, "r": p.report})

# def doctor_report_detail(request, pk):
#     p = get_object_or_404(Prescription, pk=pk, doctor=request.user)
#     if not hasattr(p, "report"):
#         drugs = [i.drug_name for i in p.items.all()]
#         inter = interactions.check_interactions(drugs)
#         dosage_issues = []
#         for d in drugs:
#             rec = dosage.recommend_for_age(d, p.patient_age)
#             dosage_issues.append({"drug": d, "issue": "" if rec else "No guideline found", "suggested": rec})
#         alts = [{"drug": d, "alternatives": alternatives.suggest_alternatives(d)} for d in drugs]
#         ok = len(inter) == 0 and all(not i["issue"] for i in dosage_issues)
#         AnalysisReport.objects.create(
#             prescription=p, interactions=inter, dosage_issues=dosage_issues, alternatives=alts, ok=ok
#         )
#     return render(request, "core/doctor_report_detail.html", {"p": p, "r": p.report})

# --- AJAX (optional, for quick extract in the upload page) ---

@csrf_exempt
@require_POST
@login_required
def api_extract(request):
    text = request.POST.get("text", "")
    items = nlp.extract_drug_items(text)
    return JsonResponse({"items": items})


from django.shortcuts import render
from django.http import JsonResponse
from core.services.nlp import extract_text_pdf
from django.contrib.auth import login, authenticate, logout


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Prescription


@login_required
def upload_prescription(request):
    if request.method == "POST":
        file = request.FILES.get("file")

        if not file:
            messages.error(request, "No file uploaded. Please select a file.")
            return redirect("upload_prescription")

        try:
            # Call new OCR/NLP auto-extraction
            extracted_text = nlp.extract_text(file.temporary_file_path() if hasattr(file, "temporary_file_path") else file)

            if not extracted_text.strip():
                messages.error(request, "❌ Could not extract text from the uploaded file. Please upload a clearer file.")
                return redirect("upload_prescription")

            # Save prescription only if valid text is found
            prescription = Prescription.objects.create(
                user=request.user,
                uploaded_file=file,
                free_text=extracted_text
            )

            # Save extracted drug items
            items = nlp.extract_drug_items(extracted_text)
            for it in items:
                PrescriptionItem.objects.create(
                    prescription=prescription,
                    drug_name=it["drug_name"],
                    dosage=it.get("dosage", ""),
                    frequency=it.get("frequency", ""),
                    duration=it.get("duration", "")
                )

            messages.success(request, "✅ Prescription uploaded and processed successfully!")
            return redirect("prescription_detail", pk=prescription.pk)

        except Exception as e:
            messages.error(request, f"⚠️ Error processing file: {str(e)}")
            return redirect("upload_prescription")

    return render(request, "core/upload_prescription.html")
# @login_required
# def upload_prescription(request):
#     if request.method == "POST":
#         form = PrescriptionUploadForm(request.POST, request.FILES)
#         if form.is_valid():
#             file = form.cleaned_data.get("uploaded_file")
#             free_text = form.cleaned_data.get("free_text", "")

#             raw_text = free_text or ""
#             if file:
#                 raw_text += "\n" + nlp.extract_text_auto(file.path)

#             # Extract items
#             items = nlp.extract_drug_items(raw_text)

#             # Create Prescription object
#             p = Prescription.objects.create(
#                 doctor=request.user,
#                 patient_name=form.cleaned_data["patient_name"],
#                 patient_age=form.cleaned_data["patient_age"],
#                 health_condition=form.cleaned_data.get("health_condition", ""),
#                 uploaded_file=file,
#                 free_text=free_text
#             )

#             # Save extracted drugs
#             for it in items:
#                 PrescriptionItem.objects.create(
#                     prescription=p,
#                     drug_name=it["drug_name"],
#                     dosage=it.get("dosage", ""),
#                     frequency=it.get("frequency", ""),
#                     duration=it.get("duration", "")
#                 )

#             return redirect("doctor_report_detail", pk=p.id)
#     else:
#         form = PrescriptionUploadForm()

#     return render(request, "core/upload_prescription.html", {"form": form})
# def upload_prescription(request):
#     if request.method == "POST" and request.FILES.get("file"):
#         file = request.FILES["file"]

#         # Extract cleaned text
#         raw_text = extract_text_from_pdf(file)

#         # Extract structured drug items
#         drugs = extract_drug_items(raw_text)

#         # Pass to template for manual review/edit
#         return render(request, "prescriptions/review.html", {
#             "text": raw_text,
#             "drugs": drugs
#         })

#     return render(request, "prescriptions/upload.html")


def save_prescription(request):
    if request.method == "POST":
        # Collect data back from form (user may have corrected names/doses)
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

        #TODO: save `medicines` into DB (Prescription, Medicine models etc.)

        return JsonResponse({"status": "success", "medicines": medicines})



# @login_required
# def patient_dashboard(request):
#     # Show prescriptions associated with this patient
#     prescriptions = Prescription.objects.filter(patient_name=request.user.username).order_by("-created_at")
#     return render(request, "core/patient_dashboard.html", {"prescriptions": prescriptions})

@login_required
def patient_dashboard(request):
    #profile = get_object_or_404(Profile, user=request.user)
    profile = Profile.objects.filter(user=request.user).first()
    prescriptions = (
        Prescription.objects.filter(patient_user=request.user)
        .select_related("doctor", "report")   # optimize queries
        .prefetch_related("items")            # load medicines
        .order_by("-created_at")
    )

    return render(
        request,
        "core/patient_dashboard.html",
        {
            "profile": profile,
            "prescriptions": prescriptions,
        },
    )


@login_required
def patient_report_detail(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk, patient_user=request.user)
    report = getattr(prescription, "report", None)
    items = prescription.items.all()  # 👈 to show medicines
    return render(
        request,
        "core/patient_report_detail.html",
        {"prescription": prescription, "report": report, "items": items},
    )



@login_required
def pharmacist_dashboard(request):
    prescriptions = (
        Prescription.objects
        .select_related("report", "doctor", "patient_user")  # fetch doctor & patient user
        .prefetch_related("items")
        .order_by("-created_at")
    )
    return render(
        request,
        "core/pharmacist_dashboard.html",
        {"prescriptions": prescriptions},
    )


@login_required
def pharmacist_prescription_detail(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk)
    report = getattr(prescription, "report", None)  # Get report if exists

    if request.method == "POST" and report:
        action = request.POST.get("action")
        if action == "accept":
            report.pharmacist_status = "accepted"
            report.pharmacist_remark = ""
        elif action == "reject":
            report.pharmacist_status = "rejected"
            report.pharmacist_remark = request.POST.get("pharmacist_remark")
        report.save()
        return redirect("pharmacist_dashboard")

    return render(request, "core/pharmacist_prescription_detail.html", {
        "prescription": prescription,
        "report": report
    })




