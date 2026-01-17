from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, StudentProfile, InstructorProfile, LiveClass, Assignment, Note


class LiveClassForm(forms.ModelForm):
    """Form for creating/updating live classes"""
    class Meta:
        model = LiveClass
        fields = ['course', 'title', 'description', 'meeting_link', 'scheduled_date', 'scheduled_time', 'duration_minutes']
        widgets = {
            'scheduled_date': forms.DateInput(attrs={'type': 'date'}),
            'scheduled_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        instructor = kwargs.pop('instructor', None)
        super().__init__(*args, **kwargs)
        if instructor:
            self.fields['course'].queryset = instructor.courses_teaching.all()


class AssignmentForm(forms.ModelForm):
    """Form for creating/updating assignments"""
    class Meta:
        model = Assignment
        fields = ['course', 'title', 'description', 'due_date', 'total_marks', 'attachment']
        widgets = {
            'due_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        instructor = kwargs.pop('instructor', None)
        super().__init__(*args, **kwargs)
        if instructor:
            self.fields['course'].queryset = instructor.courses_teaching.all()


class NoteForm(forms.ModelForm):
    """Form for creating/updating notes"""
    class Meta:
        model = Note
        fields = ['course', 'title', 'content', 'attachment', 'is_published']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6}),
        }

    def __init__(self, *args, **kwargs):
        instructor = kwargs.pop('instructor', None)
        super().__init__(*args, **kwargs)
        if instructor:
            self.fields['course'].queryset = instructor.courses_teaching.all()


class StudentRegistrationForm(UserCreationForm):
    """Registration form for students"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    phone = forms.CharField(max_length=15, required=False)
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    bio = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        required=False
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'student'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Create student profile
            StudentProfile.objects.create(
                user=user,
                bio=self.cleaned_data.get('bio', ''),
                date_of_birth=self.cleaned_data.get('date_of_birth')
            )
        return user


class InstructorRegistrationForm(UserCreationForm):
    """Registration form for instructors"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    phone = forms.CharField(max_length=15, required=False)
    bio = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        required=False
    )
    specialization = forms.CharField(max_length=100, required=False)
    experience_years = forms.IntegerField(
        initial=0,
        required=False,
        widget=forms.NumberInput(attrs={'min': 0})
    )
    qualification = forms.CharField(max_length=200, required=False)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'instructor'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Create instructor profile
            InstructorProfile.objects.create(
                user=user,
                bio=self.cleaned_data.get('bio', ''),
                specialization=self.cleaned_data.get('specialization', ''),
                experience_years=self.cleaned_data.get('experience_years', 0),
                qualification=self.cleaned_data.get('qualification', '')
            )
        return user


class UserUpdateForm(forms.ModelForm):
    """Form for updating user information"""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone']


class StudentProfileUpdateForm(forms.ModelForm):
    """Form for updating student profile"""
    class Meta:
        model = StudentProfile
        fields = ['bio', 'date_of_birth', 'address']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }


class InstructorProfileUpdateForm(forms.ModelForm):
    """Form for updating instructor profile"""
    class Meta:
        model = InstructorProfile
        fields = ['bio', 'specialization', 'experience_years', 'qualification', 
                  'linkedin_url', 'twitter_url', 'facebook_url']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'experience_years': forms.NumberInput(attrs={'min': 0}),
        }
