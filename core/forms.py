from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Prescription, PrescriptionItem, Profile

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    ROLE_CHOICES = (
        ("doctor", "Doctor"),
        ("patient", "Patient"),
        ("pharmacist", "Pharmacist"),
    )
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    license_number = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2", "role", "license_number")
        widgets = {
            "username": forms.TextInput(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"}),
            "email": forms.EmailInput(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"}),
            "password1": forms.PasswordInput(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"}),
            "password2": forms.PasswordInput(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"}),
            "role": forms.Select(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"}),
            "license_number": forms.TextInput(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        license_number = cleaned_data.get("license_number")
        if role in ["doctor", "pharmacist"] and not license_number:
            self.add_error("license_number", "License number is required for doctor and pharmacist.")

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "w-full px-4 py-2 mt-1 border rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"})
    )
class PrescriptionUploadForm(forms.Form):
    patient_name = forms.CharField(
        max_length=120,
        widget=forms.TextInput(attrs={
            "class": "w-full border rounded-lg px-3 py-2",
            "placeholder": "Enter patient name"
        })
    )

    patient_age = forms.IntegerField(
        min_value=0,
        max_value=120,
        widget=forms.NumberInput(attrs={
            "class": "w-full border rounded-lg px-3 py-2",
            "placeholder": "Enter patient age"
        })
    )

    health_condition = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            "class": "w-full border rounded-lg px-3 py-2 h-20",
            "placeholder": "Enter patient health condition (optional)"
        })
    )

    uploaded_file = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={
            "class": "w-full border rounded-lg px-3 py-2"
        })
    )

    free_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            "class": "w-full border rounded-lg px-3 py-2 h-40",
            "placeholder": "Paste prescription text here"
        })
    )

    def clean(self):
        data = super().clean()
        if not data.get("uploaded_file") and not data.get("free_text"):
            raise forms.ValidationError("Upload a file or paste prescription text.")
        return data

class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ["patient_name", "patient_age", "health_condition", "uploaded_file", "free_text"]
        widgets = {
            "patient_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Patient name"}),
            "patient_age": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Age"}),
            "health_condition": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "uploaded_file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "free_text": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
        }
class PrescriptionItemForm(forms.ModelForm):
    class Meta:
        model = PrescriptionItem
        fields = ['drug_name', 'dosage', 'frequency', 'duration']

# Create the formset for Prescription items
PrescriptionItemFormSet = forms.inlineformset_factory(
    Prescription,
    PrescriptionItem,
    form=PrescriptionItemForm,
    extra=1,          # how many blank forms to show
    can_delete=True   # allow doctor to remove items
)