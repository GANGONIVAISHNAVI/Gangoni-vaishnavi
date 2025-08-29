from django.contrib import admin
from .models import Prescription, PrescriptionItem, AnalysisReport

admin.site.register(Prescription)
admin.site.register(PrescriptionItem)
admin.site.register(AnalysisReport)
