from django.shortcuts import render, redirect,get_object_or_404, redirect 
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from academic.models import Subject
from users.models import TeacherProfile

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from academic.models import Subject, Enrollment, Attendance, Grade  # Added Attendance and Grade here
from users.models import StudentProfile

from academic.models import Subject, Enrollment, Attendance, Grade, Invoice
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from users.models import User, TeacherProfile, StudentProfile
from academic.models import Classroom, Subject, Attendance
from django.contrib.auth import logout

from django.contrib import messages
from users.models import TeacherProfile, User
from academic.models import Subject


from academic.models import Announcement

from users.models import StudentProfile
from academic.models import Classroom, Enrollment, Subject

@login_required
def admin_students(request):
    """Displays all students with class filters, subjects/teachers, and bulk class promotion."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    # Handle Bulk Class / Grade Promotion
    if request.method == 'POST':
        selected_ids = request.POST.getlist('student_ids')
        target_class_id = request.POST.get('target_classroom')

        if selected_ids and target_class_id:
            target_classroom = get_object_or_404(Classroom, id=target_class_id)
            students_to_update = StudentProfile.objects.filter(user_id__in=selected_ids)

            for student in students_to_update:
                student.current_class = target_classroom.name
                student.save()

                # Deactivate old active enrollments and create/activate the new class enrollment
                Enrollment.objects.filter(student=student, is_active=True).update(is_active=False)
                Enrollment.objects.update_or_create(
                    student=student,
                    classroom=target_classroom,
                    defaults={'is_active': True}
                )

            messages.success(request, f"Successfully moved {students_to_update.count()} student(s) to {target_classroom.name}.")
            return redirect('admin_students')
        else:
            messages.error(request, "Please select at least one student and a target classroom.")

    # Filter students by Grade / Class query parameter
    class_filter = request.GET.get('class_filter', '')
    students = StudentProfile.objects.select_related('user').all().order_by('roll_number')

    if class_filter:
        students = students.filter(current_class__icontains=class_filter)

    # Map each classroom name to its subjects and assigned teachers for fast lookup
    classrooms = Classroom.objects.prefetch_related('subjects__teacher__user').all()
    class_subjects_map = {c.name: list(c.subjects.all()) for c in classrooms}

    # Attach matching subjects and teachers directly onto each student object
    student_list = []
    for s in students:
        student_list.append({
            'profile': s,
            'subjects': class_subjects_map.get(s.current_class, [])
        })

    return render(request, 'dashboards/admin_students.html', {
        'student_list': student_list,
        'classrooms': classrooms,
        'class_filter': class_filter,
    })


@login_required
def admin_announcements(request):
    """Dedicated sub-page for administrators to view and manage all school announcements."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    announcements = Announcement.objects.select_related('author', 'target_classroom').order_by('-date_posted')
    return render(request, 'dashboards/admin_announcements.html', {'announcements': announcements})


@login_required
def admin_delete_announcement(request, announcement_id):
    """Deletes an announcement from the noticeboard."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    notice = get_object_or_404(Announcement, id=announcement_id)
    if request.method == 'POST':
        notice.delete()
        messages.success(request, "Announcement deleted successfully.")
    return redirect('admin_announcements')


@login_required
def admin_teachers(request):
    """Dedicated sub-page to view and manage all school teachers."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    teachers = TeacherProfile.objects.select_related('user').prefetch_related('assigned_subjects__classroom').all()
    return render(request, 'dashboards/admin_teachers.html', {'teachers': teachers})


@login_required
def admin_edit_teacher(request, user_id):
    """Allows administrators to update a teacher's details and employee ID."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    teacher = get_object_or_404(TeacherProfile, user_id=user_id)

    if request.method == 'POST':
        teacher.user.first_name = request.POST.get('first_name', '')
        teacher.user.last_name = request.POST.get('last_name', '')
        teacher.user.email = request.POST.get('email', '')
        teacher.user.is_active = request.POST.get('is_active') == 'on'
        teacher.user.save()

        teacher.employee_id = request.POST.get('employee_id', teacher.employee_id)
        teacher.save()

        messages.success(request, f"Updated profile for {teacher.user.get_full_name() or teacher.user.username}.")
        return redirect('admin_teachers')

    return render(request, 'dashboards/admin_edit_teacher.html', {'teacher': teacher})


@login_required
def admin_delete_teacher(request, user_id):
    """Removes a teacher account from the system."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    teacher_user = get_object_or_404(User, id=user_id, role='teacher')
    if request.method == 'POST':
        name = teacher_user.get_full_name() or teacher_user.username
        teacher_user.delete()
        messages.success(request, f"Teacher {name} has been removed.")
    return redirect('admin_teachers')



# ─── SEPARATED ADMIN PAGES ───

@login_required
def admin_enrollment(request):
    """Dedicated sub-page for enrollment and school setup shortcuts."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
    return render(request, 'dashboards/admin_enrollment.html')


@login_required
def admin_finance(request):
    """Dedicated page for managing fee structures, batch billing, and invoices."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
    all_invoices = Invoice.objects.select_related('student__user', 'term').order_by('-due_date')
    return render(request, 'dashboards/admin_finance.html', {'all_invoices': all_invoices})


@login_required
def admin_reports(request):
    """Dedicated page for live attendance logs and CSV spreadsheet exports."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
    recent_attendance = Attendance.objects.select_related('student__user', 'subject').order_by('-date')[:20]
    return render(request, 'dashboards/admin_reports.html', {'recent_attendance': recent_attendance})


# ─── SEPARATED STUDENT PAGES ───

from academic.models import AcademicTerm, Grade, Invoice

@login_required
def student_grades(request):
    """Displays student results filtered by Year and Term, locked until term fees are fully paid."""
    if request.user.role != 'student':
        return redirect('dashboard_home')

    student_profile = get_object_or_404(StudentProfile, user=request.user)
    terms = AcademicTerm.objects.all().order_by('-year', 'name')
    years = sorted(list(set(t.year for t in terms)), reverse=True)

    # Read Year and Term filters from URL parameters
    selected_year = request.GET.get('year')
    selected_term_id = request.GET.get('term_id')

    if selected_term_id:
        selected_term = AcademicTerm.objects.filter(id=selected_term_id).first()
    elif selected_year:
        selected_term = AcademicTerm.objects.filter(year=selected_year).order_by('name').first()
    else:
        selected_term = AcademicTerm.objects.filter(is_active=True).first() or terms.first()

    # Check if fees for the selected term are fully paid
    fees_cleared = True
    outstanding_balance = 0

    if selected_term:
        term_invoices = Invoice.objects.filter(student=student_profile, term=selected_term)
        unpaid_invoices = term_invoices.exclude(status='Paid')
        if unpaid_invoices.exists():
            fees_cleared = False
            outstanding_balance = sum(inv.balance_outstanding for inv in unpaid_invoices)

        # Only fetch grades if fees are cleared
        if fees_cleared:
            grades = Grade.objects.filter(
                student=student_profile,
                assessment__term=selected_term
            ).select_related('assessment__subject', 'assessment__term').order_by('assessment__subject__name', 'assessment__date_issued')
        else:
            grades = Grade.objects.none()
    else:
        grades = Grade.objects.none()

    return render(request, 'dashboards/student_grades.html', {
        'student_profile': student_profile,
        'terms': terms,
        'years': years,
        'selected_year': int(selected_year) if selected_year else (selected_term.year if selected_term else None),
        'selected_term': selected_term,
        'grades': grades,
        'fees_cleared': fees_cleared,
        'outstanding_balance': outstanding_balance,
    })



@login_required
def student_fees(request):
    """Dedicated page for student tuition invoices and balances."""
    if request.user.role != 'student':
        return redirect('dashboard_home')
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    invoices = Invoice.objects.filter(student=student_profile).order_by('-due_date')
    return render(request, 'dashboards/student_fees.html', {'invoices': invoices, 'student_profile': student_profile})


# ─── SEPARATED TEACHER PAGES ───

@login_required
def teacher_notices(request):
    """Dedicated page for teachers to read and post classroom notices."""
    if request.user.role != 'teacher':
        return redirect('dashboard_home')
    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    my_subjects = Subject.objects.filter(teacher=teacher_profile)
    from django.db import models
    announcements = Announcement.objects.filter(
        models.Q(target_classroom__in=[s.classroom for s in my_subjects]) |
        models.Q(target_classroom__isnull=True)
    ).distinct().order_by('-date_posted')
    return render(request, 'dashboards/teacher_notices.html', {'subjects': my_subjects, 'announcements': announcements})


def custom_logout_view(request):
    """Logs out the active user session and redirects instantly to the login screen."""
    logout(request)
    return redirect('login')



class CustomLoginView(auth_views.LoginView):
    """Custom login view that routes users based on their internal role."""
    template_name = 'registration/login.html'

@login_required
def dashboard_redirect(request):
    user = request.user
    if user.role == 'admin' or user.is_superuser:
        return redirect('admin_dashboard')
    elif user.role == 'teacher':
        return redirect('teacher_dashboard')
    elif user.role == 'student':
        return redirect('student_dashboard')
    elif user.role == 'parent':
        return redirect('parent_dashboard')  # Add this redirection link
    return redirect('login')


# --- PORTAL VIEWS ---

import json  # Add this import at the top of users/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from users.models import User, TeacherProfile, StudentProfile
from academic.models import Classroom, Subject, Attendance, Invoice

@login_required
def admin_dashboard(request):
    """Aggregates metrics and structural chart parameters for the admin desk."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
        
    total_students = StudentProfile.objects.count()
    total_teachers = TeacherProfile.objects.count()
    total_classrooms = Classroom.objects.count()
    total_subjects = Subject.objects.count()
    
    recent_attendance = Attendance.objects.select_related('student__user', 'subject').order_by('-date')[:5]
    all_invoices = Invoice.objects.select_related('student__user').order_by('-due_date')[:5]

    # --- CHART LOGIC 1: DEMOGRAPHICS DATA AGGREGATION ---
    classrooms = Classroom.objects.all()
    classroom_labels = [c.name for c in classrooms]
    classroom_student_counts = [StudentProfile.objects.filter(current_class=c.name).count() for c in classrooms]

    # --- CHART LOGIC 2: FINANCIAL PERFORMANCE AGGREGATION ---
    invoices = Invoice.objects.all()
    total_due = sum(inv.amount_due for inv in invoices)
    total_paid = sum(inv.amount_paid for inv in invoices)
    total_outstanding = total_due - total_paid

    context = {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_classrooms': total_classrooms,
        'total_subjects': total_subjects,
        'recent_attendance': recent_attendance,
        'all_invoices': all_invoices,
        
        # Pass JSON strings to context for easy JavaScript reading
        'classroom_labels': json.dumps(classroom_labels),
        'classroom_student_counts': json.dumps(classroom_student_counts),
        'financial_metrics': json.dumps([float(total_paid), float(total_outstanding)]),
    }
    return render(request, 'dashboards/admin_dashboard.html', context)

@login_required
def teacher_dashboard(request):
    if request.user.role != 'teacher':
        return redirect('dashboard_home')
        
    # Get the teacher profile and find all subjects assigned to them
    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    my_subjects = Subject.objects.filter(teacher=teacher_profile)
    from django.db import models
    announcements = Announcement.objects.filter(
        models.Q(target_classroom__in=[s.classroom for s in my_subjects]) | 
        models.Q(target_classroom__isnull=True)
    ).distinct().order_by('-date_posted')[:5]
    
    # Crucial step: 'announcements' must be explicitly passed into this context bundle
    return render(request, 'dashboards/teacher_dashboard.html', {
        'subjects': my_subjects, 
        'announcements': announcements
    })

@login_required
def student_dashboard(request):
    """Gathers data parameters specific to the logged-in student user."""
    if request.user.role != 'student':
        return redirect('dashboard_home')
        
    # Get the student's unique profile details
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    
    # 1. Find what classroom the student is actively enrolled in
    active_enrollment = Enrollment.objects.filter(student=student_profile, is_active=True).first()
    invoices = Invoice.objects.filter(student=student_profile).order_by('-due_date')
    
    my_subjects = []
    attendance_records = []
    grades = []
    attendance_percentage = 100.0

    if active_enrollment:
        # 2. Get all subjects taught in that classroom
        my_subjects = Subject.objects.filter(classroom=active_enrollment.classroom)
        
        # 3. Pull historical attendance logs for this student
        # FIND THIS LINE:
# attendance_records = Attendance.objects.filter(student=student_profile).order_range = '-date'

# AND REPLACE IT WITH THIS CORRECTED VERSION:
        attendance_records = Attendance.objects.filter(student=student_profile).order_by('-date')

        
        # Calculate overall attendance percentage metric
        total_days = attendance_records.count()
        if total_days > 0:
            days_present = attendance_records.filter(status__in=['Present', 'Late']).count()
            attendance_percentage = round((days_present / total_days) * 100, 1)
        else:
            attendance_percentage = "No logs recorded yet"
            
        # 4. Pull all grades/marks recorded for this student
        grades = Grade.objects.filter(student=student_profile).select_related('assessment__subject')
        from django.db import models
    announcements = Announcement.objects.filter(
        models.Q(target_classroom__in=[s.classroom for s in my_subjects]) | 
        models.Q(target_classroom__isnull=True)
    ).distinct().order_by('-date_posted')[:5]
    
    context = {
        'student_profile': student_profile,
        'classroom': active_enrollment.classroom if active_enrollment else None,
        'subjects': my_subjects,
        'attendance_records': attendance_records,
        'attendance_percentage': attendance_percentage,
        'grades': grades,
        'invoices': invoices, # Add this row
         'announcements': announcements
    }
    
    return render(request, 'dashboards/student_dashboard.html', context)


import csv
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from users.models import StudentProfile
from academic.models import Invoice

@login_required
def export_student_roster_csv(request):
    """Generates a downloadable CSV containing the entire active student directory."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=401)

    # Setup the browser response header layout to trigger a file attachment download
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="student_roster_report.csv"'

    writer = csv.writer(response)
    # Write the column headers structure
    writer.writerow(['Roll Number', 'First Name', 'Last Name', 'Email', 'Classroom Section', 'Date of Birth'])

    # Fetch active students with related user authentication profiles efficiently
    students = StudentProfile.objects.select_related('user').all()
    for student in students:
        writer.writerow([
            student.roll_number,
            student.user.first_name,
            student.user.last_name,
            student.user.email,
            student.current_class,
            student.date_of_birth
        ])

    return response

@login_required
def export_fee_balances_csv(request):
    """Generates a downloadable CSV report of all invoices highlight outstanding balances."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=401)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="outstanding_fee_balances.csv"'

    writer = csv.writer(response)
    writer.writerow(['Student Username', 'Invoice Title', 'Total Amount Due', 'Amount Paid', 'Balance Outstanding', 'Status'])

    invoices = Invoice.objects.select_related('student__user').all()
    for invoice in invoices:
        writer.writerow([
            invoice.student.user.username,
            invoice.title,
            invoice.amount_due,
            invoice.amount_paid,
            invoice.balance_outstanding,
            invoice.get_status_display()
        ])

    return response

    from academic.models import Subject, Enrollment, Attendance, Grade, Invoice
from users.models import ParentProfile

@login_required
def parent_dashboard(request):
    """Displays a parent's student dashboard tracking metrics for all linked children."""
    if request.user.role != 'parent':
        return redirect('dashboard_home')

    parent = get_object_or_404(ParentProfile, user=request.user)
    linked_children = parent.students.all()

    # If the parent clicks on a specific child, load that child's data
    selected_student_id = request.GET.get('student_id')
    selected_child = None
    child_data = {}

    if selected_student_id:
        selected_child = get_object_or_404(StudentProfile, user_id=selected_student_id, parents=parent)
    elif linked_children.exists():
        # Default to the first child if none is selected
        selected_child = linked_children.first()

    if selected_child:
        active_enrollment = Enrollment.objects.filter(student=selected_child, is_active=True).first()
        attendance_records = Attendance.objects.filter(student=selected_child).order_by('-date')
        
        # Calculate attendance percentage metric
        total_days = attendance_records.count()
        attendance_percentage = 100.0
        if total_days > 0:
            days_present = attendance_records.filter(status__in=['Present', 'Late']).count()
            attendance_percentage = round((days_present / total_days) * 100, 1)
        else:
            attendance_percentage = "No logs recorded"

        child_data = {
            'classroom': active_enrollment.classroom if active_enrollment else None,
            'subjects': Subject.objects.filter(classroom=active_enrollment.classroom) if active_enrollment else [],
            'grades': Grade.objects.filter(student=selected_child).select_related('assessment__subject'),
            'invoices': Invoice.objects.filter(student=selected_child).order_by('-due_date'),
            'attendance_percentage': attendance_percentage,
            'attendance_records': attendance_records[:10], # Last 10 days log
        }

    context = {
        'linked_children': linked_children,
        'selected_child': selected_child,
        'child_data': child_data,
    }
    return render(request, 'dashboards/parent_dashboard.html', context)

from django.contrib import messages
from academic.models import Announcement

@login_required
def admin_post_announcement(request):
    """Allows administrators to post system-wide notices directly from the frontend panel."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')

        if title and content:
            Announcement.objects.create(
                title=title,
                content=content,
                author=request.user,
                target_classroom=None  # Broadcasts to the entire school
            )
            messages.success(request, f"Global notice '{title}' has been successfully broadcast.")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Please fill out both the title and content fields.")

    return render(request, 'academic/admin_post_announcement.html')

