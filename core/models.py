# from django.db import models
# from django.contrib.auth.models import User

# class Prescription(models.Model):
#     doctor = models.ForeignKey(User, on_delete=models.CASCADE)
#     patient_name = models.CharField(max_length=120)
#     patient_age = models.PositiveIntegerField()
#     health_condition = models.TextField(blank=True)  # Optional health condition
#     uploaded_file = models.FileField(upload_to="prescriptions/", null=True, blank=True)
#     free_text = models.TextField(blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.patient_name} ({self.patient_age}) — {self.created_at:%Y-%m-%d}"

# class PrescriptionItem(models.Model):
#     prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="items")
#     drug_name = models.CharField(max_length=120)
#     dosage = models.CharField(max_length=120, blank=True)
#     frequency = models.CharField(max_length=120, blank=True)
#     duration = models.CharField(max_length=120, blank=True)

    

#     def __str__(self):
#         parts = [self.drug_name]
#         if self.dosage: parts.append(self.dosage)
#         if self.frequency: parts.append(self.frequency)
#         if self.duration: parts.append(self.duration)
#         return " • ".join(parts)

# class AnalysisReport(models.Model):
#     prescription = models.OneToOneField(Prescription, on_delete=models.CASCADE, related_name="report")
#     interactions = models.JSONField(default=list)   # List of dicts: [{drug_a, drug_b, severity, mechanism, clinical_management, evidence}]
#     dosage_issues = models.JSONField(default=list)  # List of dicts: [{drug, issue, suggested}]
#     alternatives = models.JSONField(default=list)   # List of dicts: [{drug, alternatives: [...]}]
#     ok = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     pharmacist_status = models.CharField(
#         max_length=20,
#         choices=[("pending", "Pending"), ("accepted", "Accepted"), ("rejected", "Rejected")],
#         default="pending"
#     )
#     pharmacist_remark = models.TextField(blank=True, null=True)

#     doctor = models.ForeignKey(
#         'Doctor',  # or User if you link directly to auth user
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="reports"
#     )

#     def __str__(self):
#         status = "SAFE" if self.ok else "ATTENTION"
#         return f"{self.prescription} — {status}"



# class Doctor(models.Model):
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     specialization = models.CharField(max_length=100, blank=True, null=True)

#     def __str__(self):
#         return self.user.get_full_name() or self.user.username

from django.db import models
from django.contrib.auth.models import User

ROLE_CHOICES = (
    ("doctor", "Doctor"),
    ("patient", "Patient"),
    ("pharmacist", "Pharmacist"),
)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    license_number = models.CharField(max_length=50, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True) 
    def __str__(self):
        return f"{self.user.username} ({self.role})"



class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Prescription(models.Model):
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="prescriptions")
    patient_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="patient_prescriptions", null=True, blank=True)  # 👈 add this
    patient_name = models.CharField(max_length=120)
    patient_age = models.PositiveIntegerField()
    health_condition = models.TextField(blank=True)
    uploaded_file = models.FileField(upload_to="prescriptions/", null=True, blank=True)
    free_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient_name} ({self.patient_age}) — {self.created_at:%Y-%m-%d}"


class PrescriptionItem(models.Model):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="items")
    drug_name = models.CharField(max_length=120)
    dosage = models.CharField(max_length=120, blank=True)
    frequency = models.CharField(max_length=120, blank=True)
    duration = models.CharField(max_length=120, blank=True)

    def __str__(self):
        parts = [self.drug_name]
        if self.dosage:
            parts.append(self.dosage)
        if self.frequency:
            parts.append(self.frequency)
        if self.duration:
            parts.append(self.duration)
        return " • ".join(parts)


class AnalysisReport(models.Model):
    prescription = models.OneToOneField(
        Prescription, on_delete=models.CASCADE, related_name="report"
    )
    interactions = models.JSONField(default=list)   # [{drug_a, drug_b, severity, ...}]
    dosage_issues = models.JSONField(default=list)  # [{drug, issue, suggested}]
    alternatives = models.JSONField(default=list)   # [{drug, alternatives: [...]}]
    ok = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Pharmacist review
    pharmacist_status = models.CharField(
        max_length=20,
        choices=[("pending", "Pending"), ("accepted", "Accepted"), ("rejected", "Rejected")],
        default="pending"
    )
    pharmacist_remark = models.TextField(blank=True, null=True)

    # Link back to doctor (optional, in case needed explicitly)
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports"
    )

    def __str__(self):
        status = "SAFE" if self.ok else "ATTENTION"
        return f"{self.prescription} — {status} — {self.pharmacist_status}"
