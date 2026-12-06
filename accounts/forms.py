from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser, InternshipRequest


class StudentRegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'student_id', 'faculty')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'student_id', 'faculty')


class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ('company_name', 'position', 'description')
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}
