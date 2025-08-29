from django.urls import path,include
from . import views

urlpatterns = [
    # path("accounts/", include("django.contrib.auth.urls")),

    path("pharmacist/prescription/<int:pk>/", views.pharmacist_prescription_detail, name="pharmacist_prescription_detail"),

  

    path("", views.doctor_dashboard, name="doctor_dashboard"),
    path("doctor/upload/", views.doctor_upload, name="doctor_upload"),
    path("doctor/report/<int:pk>/", views.doctor_report_detail, name="doctor_report_detail"),


    # add patient routes
    path("patient/", views.patient_dashboard, name="patient_dashboard"),
    path("patient/report/<int:pk>/", views.patient_report_detail, name="patient_report_detail"),


    path("pharmacist/", views.pharmacist_dashboard, name="pharmacist_dashboard"),
    path("pharmacist/prescription/<int:pk>/", views.pharmacist_prescription_detail, name="pharmacist_prescription_detail"),




    # path("login/", views.login_view, name="login"),

    # AJAX
    path("api/extract/", views.api_extract, name="api_extract"),
]
