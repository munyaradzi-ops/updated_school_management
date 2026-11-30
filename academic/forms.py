from django import forms
from users.models import User
from .models import (
    Classroom, Subject, AcademicTerm, FeeStructure, 
    Invoice, Enrollment, SchoolResource
)

INPUT_STYLE = 'w-full px-4 py-2.5 rounded-lg border border-gray-200 focus:outline-none text-sm bg-white'


class CustomUserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': INPUT_STYLE, 'placeholder': 'Enter temporary password'}))
    roll_number = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'Required if Student (e.g., STU-001)'}))
    current_class = forms.ModelChoiceField(queryset=Classroom.objects.all(), required=False, widget=forms.Select(attrs={'class': INPUT_STYLE}))
    employee_id = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'Required if Teacher (e.g., TCH-01)'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'jdoe'}),
            'first_name': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'John'}),
            'last_name': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'Doe'}),
            'email': forms.EmailInput(attrs={'class': INPUT_STYLE, 'placeholder': 'john@school.ac.zw'}),
            'role': forms.Select(attrs={'class': INPUT_STYLE}),
        }


class ClassroomForm(forms.ModelForm):
    class Meta:
        model = Classroom
        fields = ['name', 'section', 'room_number']
        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., Grade 10-A'}),
            'section': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., Science'}),
            'room_number': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., Block B - Room 4'}),
        }


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'classroom', 'teacher']
        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., Mathematics'}),
            'code': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., MATH101'}),
            'classroom': forms.Select(attrs={'class': INPUT_STYLE}),
            'teacher': forms.Select(attrs={'class': INPUT_STYLE}),
        }


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['student', 'classroom', 'is_active']
        widgets = {
            'student': forms.Select(attrs={'class': INPUT_STYLE}),
            'classroom': forms.Select(attrs={'class': INPUT_STYLE}),
            'is_active': forms.CheckboxInput(attrs={'class': 'h-4 w-4 text-indigo-600 rounded border-gray-300'}),
        }


class FeeStructureForm(forms.ModelForm):
    class Meta:
        model = FeeStructure
        fields = ['title', 'grade_level', 'term', 'amount_required']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., Term 3 Standard Tuition'}),
            'grade_level': forms.Select(attrs={'class': INPUT_STYLE}),
            'term': forms.Select(attrs={'class': INPUT_STYLE}),
            'amount_required': forms.NumberInput(attrs={'class': INPUT_STYLE, 'placeholder': '450.00'}),
        }


class SingleInvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['student', 'term', 'title', 'amount_due', 'due_date']
        widgets = {
            'student': forms.Select(attrs={'class': INPUT_STYLE}),
            'term': forms.Select(attrs={'class': INPUT_STYLE}),
            'title': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., Exam Fee / Extra Levy'}),
            'amount_due': forms.NumberInput(attrs={'class': INPUT_STYLE, 'placeholder': '50.00'}),
            'due_date': forms.DateInput(attrs={'class': INPUT_STYLE, 'type': 'date'}),
        }


class SchoolResourceForm(forms.ModelForm):
    class Meta:
        model = SchoolResource
        fields = ['name', 'category', 'quantity', 'condition', 'assigned_classroom', 'assigned_teacher', 'notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'e.g., Dell Latitude Laptops'}),
            'category': forms.Select(attrs={'class': INPUT_STYLE}),
            'quantity': forms.NumberInput(attrs={'class': INPUT_STYLE, 'min': '0'}),
            'condition': forms.Select(attrs={'class': INPUT_STYLE}),
            'assigned_classroom': forms.Select(attrs={'class': INPUT_STYLE}),
            'assigned_teacher': forms.Select(attrs={'class': INPUT_STYLE}),
            'notes': forms.TextInput(attrs={'class': INPUT_STYLE, 'placeholder': 'Serial numbers, storage room, or remarks...'}),
        }
