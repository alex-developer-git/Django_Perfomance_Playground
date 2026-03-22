from django import forms
from django.core.exceptions import ValidationError
from .models import User, ImportBooks


class LoginForm(forms.Form):
    """Form for collecting a user's name and age."""
    name = forms.CharField(max_length=35, label="Name",
                           widget=forms.TextInput(attrs={"class": "forms-control",
                                                         "placeholder": "Enter your name"}))
    age = forms.IntegerField(min_value=0, label="Age",
                             widget=forms.NumberInput(attrs={"class": "form-control",
                                                             "placeholder": "Your age"}))


class ImportForm(forms.ModelForm):
    """Form for uploading a CSV file and user email."""
    class Meta:
        model = ImportBooks
        fields = ["file", "user_email"]

    def clean_file(self):
        file = self.cleaned_data.get("file")
        if not file.name.lower().endswith(".csv"):
            raise ValidationError(f"File must be .csv format")
        if not file.size:
            raise ValidationError(f"File is empty")
        return file
