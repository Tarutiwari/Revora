from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from revoraapp.models import UserDetails, Userpost, CompanyProfile, JobPosting, JobApplication

class CustomSignupForm(UserCreationForm):
    ROLE_CHOICES = (
        ('seeker', 'Job Seeker'),
        ('employer', 'Employer / Company'),
    )
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.RadioSelect, required=True, initial='seeker')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class UserDetailsForm(forms.ModelForm):
    email = forms.EmailField(required=True, help_text="This email will be used for job notifications.")

    class Meta:
        model = UserDetails
        fields = ['name', 'email', 'phone', 'city', 'skills', 'experience', 'education', 'resume', 'profile_picture']

class CompanyProfileForm(forms.ModelForm):
    class Meta:
        model = CompanyProfile
        fields = ['company_name', 'description', 'website', 'email', 'logo', 'location']

class JobPostingForm(forms.ModelForm):
    class Meta:
        model = JobPosting
        fields = ['title', 'description', 'requirements', 'salary_range', 'location', 'job_type']

class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['resume', 'cover_letter']

class UserpostForm(forms.ModelForm):
    class Meta:
        model = Userpost
        fields = ['image','caption']
