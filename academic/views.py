from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import date

# Consolidated imports from local academic and user models
from .models import (
    Subject, Enrollment, Attendance, Assessment, 
    Grade, Announcement, Invoice, Payment, AcademicTerm, FeeStructure
)
from users.models import TeacherProfile, StudentProfile



from .forms import CustomUserCreationForm, ClassroomForm, SubjectForm, FeeStructureForm, SingleInvoiceForm
from users.models import User, ParentProfile

from .models import (
    Subject, Enrollment, Attendance, Assessment, 
    Grade, Announcement, Invoice, Payment, AcademicTerm, FeeStructure, SchoolResource
)
from .forms import (
    CustomUserCreationForm, ClassroomForm, SubjectForm, 
    FeeStructureForm, SingleInvoiceForm, EnrollmentForm, SchoolResourceForm
)

@login_required
def admin_resources(request):
    """Displays all school resources with category filters and a form to add new items."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    if request.method == 'POST':
        form = SchoolResourceForm(request.POST)
        if form.is_valid():
            item = form.save()
            messages.success(request, f"Resource '{item.name}' added to inventory.")
            return redirect('academic:admin_resources')
    else:
        form = SchoolResourceForm()

    category_filter = request.GET.get('category', '')
    resources = SchoolResource.objects.select_related('assigned_classroom', 'assigned_teacher__user').order_by('-last_updated')
    if category_filter:
        resources = resources.filter(category=category_filter)

    return render(request, 'academic/admin_resources.html', {
        'form': form,
        'resources': resources,
        'category_choices': SchoolResource.CATEGORY_CHOICES,
        'category_filter': category_filter,
    })


@login_required
def admin_edit_resource(request, resource_id):
    """Allows administrators to update resource quantities, condition, or assignments."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    resource = get_object_or_404(SchoolResource, id=resource_id)
    if request.method == 'POST':
        form = SchoolResourceForm(request.POST, instance=resource)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated '{resource.name}'.")
            return redirect('academic:admin_resources')
    else:
        form = SchoolResourceForm(instance=resource)

    return render(request, 'academic/generic_form.html', {
        'form': form,
        'title': f"Edit Resource: {resource.name}",
        'subtitle': 'Update inventory quantity, working condition, or room assignment.',
        'badge': 'Resource Inventory'
    })


@login_required
def admin_delete_resource(request, resource_id):
    """Deletes a resource item from the inventory."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    resource = get_object_or_404(SchoolResource, id=resource_id)
    if request.method == 'POST':
        name = resource.name
        resource.delete()
        messages.success(request, f"Removed '{name}' from inventory.")
    return redirect('academic:admin_resources')


@login_required
def teacher_class_students(request, subject_id):
    """Displays all students enrolled in a teacher's assigned class/subject with a subject switcher."""
    if request.user.role != 'teacher':
        return redirect('dashboard_home')

    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    all_subjects = Subject.objects.filter(teacher=teacher_profile).select_related('classroom')
    subject = get_object_or_404(Subject, id=subject_id, teacher=teacher_profile)
    enrollments = Enrollment.objects.filter(classroom=subject.classroom, is_active=True).select_related('student__user')

    return render(request, 'academic/teacher_class_students.html', {
        'subject': subject,
        'all_subjects': all_subjects,
        'enrollments': enrollments
    })


@login_required
def teacher_subject_results(request, subject_id):
    """Displays student results for a subject filtered by Academic Term with a subject switcher."""
    if request.user.role != 'teacher':
        return redirect('dashboard_home')

    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    all_subjects = Subject.objects.filter(teacher=teacher_profile).select_related('classroom')
    subject = get_object_or_404(Subject, id=subject_id, teacher=teacher_profile)
    terms = AcademicTerm.objects.all().order_by('-year', 'name')
    
    selected_term_id = request.GET.get('term_id')
    if selected_term_id:
        selected_term = AcademicTerm.objects.filter(id=selected_term_id).first()
    else:
        selected_term = AcademicTerm.objects.filter(is_active=True).first()

    assessments = Assessment.objects.filter(subject=subject)
    if selected_term:
        assessments = assessments.filter(term=selected_term)
    assessments = assessments.order_by('date_issued')

    enrollments = Enrollment.objects.filter(classroom=subject.classroom, is_active=True).select_related('student__user')
    grades = Grade.objects.filter(assessment__in=assessments)
    grade_lookup = {(g.student_id, g.assessment_id): g.marks_obtained for g in grades}

    student_rows = []
    for enr in enrollments:
        scores = []
        total_scored = 0
        total_max = 0
        for a in assessments:
            mark = grade_lookup.get((enr.student.user_id, a.id))
            scores.append({'assessment': a, 'mark': mark})
            if mark is not None:
                total_scored += mark
                total_max += a.max_marks
        percentage = round((total_scored / total_max) * 100, 1) if total_max > 0 else None
        student_rows.append({
            'student': enr.student,
            'scores': scores,
            'total_scored': total_scored,
            'total_max': total_max,
            'percentage': percentage
        })

    return render(request, 'academic/teacher_subject_results.html', {
        'subject': subject,
        'all_subjects': all_subjects,
        'terms': terms,
        'selected_term': selected_term,
        'assessments': assessments,
        'student_rows': student_rows
    })



@login_required
def admin_register_user(request):
    """Creates a User and automatically builds their Student, Teacher, or Parent profile."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            role = form.cleaned_data['role']
            classroom = form.cleaned_data.get('current_class')

            if role == 'student':
                student = StudentProfile.objects.create(
                    user=user,
                    roll_number=form.cleaned_data.get('roll_number') or f"STU-{user.id}",
                    current_class=classroom.name if classroom else ""
                )
                if classroom:
                    Enrollment.objects.create(student=student, classroom=classroom)
            elif role == 'teacher':
                TeacherProfile.objects.create(
                    user=user,
                    employee_id=form.cleaned_data.get('employee_id') or f"TCH-{user.id}"
                )
            elif role == 'parent':
                ParentProfile.objects.create(user=user)

            messages.success(request, f"Account created for {user.username} ({role}).")
            return redirect('admin_dashboard')
    else:
        form = CustomUserCreationForm()

    return render(request, 'academic/generic_form.html', {
        'form': form,
        'title': 'Register New User',
        'subtitle': 'Create an account and automatically generate their role profile.',
        'badge': 'User Management'
    })


@login_required
def admin_create_classroom(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
    if request.method == 'POST':
        form = ClassroomForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Classroom created successfully.")
            return redirect('admin_dashboard')
    else:
        form = ClassroomForm()
    return render(request, 'academic/generic_form.html', {
        'form': form, 'title': 'Create Classroom', 'subtitle': 'Add a new class section or grade group.', 'badge': 'Academics'
    })


@login_required
def admin_create_subject(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject assigned successfully.")
            return redirect('admin_dashboard')
    else:
        form = SubjectForm()
    return render(request, 'academic/generic_form.html', {
        'form': form, 'title': 'Assign Subject', 'subtitle': 'Create a course and assign a teacher.', 'badge': 'Academics'
    })


@login_required
def admin_create_fee_structure(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
    if request.method == 'POST':
        form = FeeStructureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Fee structure policy saved.")
            return redirect('admin_finance')
    else:
        form = FeeStructureForm()
    return render(request, 'academic/generic_form.html', {
        'form': form, 'title': 'Define Fee Structure', 'subtitle': 'Set standard tuition rates by Grade and Term.', 'badge': 'Finance'
    })


@login_required
def admin_create_invoice(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')
    if request.method == 'POST':
        form = SingleInvoiceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Single invoice issued successfully.")
            return redirect('admin_finance')
    else:
        form = SingleInvoiceForm()
    return render(request, 'academic/generic_form.html', {
        'form': form, 'title': 'Issue Single Invoice', 'subtitle': 'Bill an individual student for tuition or levies.', 'badge': 'Finance'
    })



# ─── TEACHER MANAGEMENT WORKFLOWS ───

@login_required
def take_attendance(request, subject_id):
    """Allows a teacher to view a classroom roster and mark daily attendance records."""
    if request.user.role != 'teacher':
        return redirect('dashboard_home')
        
    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    subject = get_object_or_404(Subject, id=subject_id, teacher=teacher_profile)
    enrolled_students = Enrollment.objects.filter(classroom=subject.classroom, is_active=True)
    today = date.today()

    if request.method == 'POST':
        for enrollment in enrolled_students:
            student_id = enrollment.student.user.id
            status = request.POST.get(f'status_{student_id}', 'Present')
            remarks = request.POST.get(f'remarks_{student_id}', '')

            Attendance.objects.update_or_create(
                student=enrollment.student,
                subject=subject,
                date=today,
                defaults={'status': status, 'remarks': remarks}
            )
            
        messages.success(request, f"Attendance for {subject.name} successfully saved for {today}.")
        return redirect('teacher_dashboard')

    context = {
        'subject': subject,
        'enrolled_students': enrolled_students,
        'today': today,
    }
    return render(request, 'academic/take_attendance.html', context)


@login_required
def create_assessment(request, subject_id):
    """Allows a teacher to give work/assignments or exams linked to a term."""
    if request.user.role != 'teacher':
        return redirect('dashboard_home')
        
    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    subject = get_object_or_404(Subject, id=subject_id, teacher=teacher_profile)
    terms = AcademicTerm.objects.all().order_by('-year', 'name')
    active_term = AcademicTerm.objects.filter(is_active=True).first()

    if request.method == 'POST':
        name = request.POST.get('name')
        assessment_type = request.POST.get('assessment_type')
        instructions = request.POST.get('instructions', '')
        max_marks = request.POST.get('max_marks')
        date_issued = request.POST.get('date_issued')
        term_id = request.POST.get('term_id')
        term = AcademicTerm.objects.filter(id=term_id).first() if term_id else active_term

        assessment = Assessment.objects.create(
            subject=subject,
            term=term,
            name=name,
            assessment_type=assessment_type,
            instructions=instructions,
            max_marks=max_marks,
            date_issued=date_issued
        )
        messages.success(request, f"Work/Assessment '{name}' assigned to {subject.classroom.name}.")
        return redirect('academic:enter_marks', assessment_id=assessment.id)

    return render(request, 'academic/create_assessment.html', {
        'subject': subject,
        'terms': terms,
        'active_term': active_term
    })



@login_required
def enter_marks(request, assessment_id):
    """Allows an instructor to batch-input scores for all students enrolled in the class."""
    if request.user.role != 'teacher':
        return redirect('dashboard_home')

    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    all_subjects = Subject.objects.filter(teacher=teacher_profile).select_related('classroom')
    assessment = get_object_or_404(Assessment, id=assessment_id, subject__teacher=teacher_profile)
    enrolled_students = Enrollment.objects.filter(classroom=assessment.subject.classroom, is_active=True).select_related('student__user')

    if request.method == 'POST':
        for enrollment in enrolled_students:
            student_id = enrollment.student.user.id
            score = request.POST.get(f'marks_{student_id}')
            remarks = request.POST.get(f'remarks_{student_id}', '')

            if score != '' and score is not None:
                Grade.objects.update_or_create(
                    student=enrollment.student,
                    assessment=assessment,
                    defaults={'marks_obtained': score, 'remarks': remarks}
                )

        messages.success(request, f"Grades saved successfully for {assessment.name}.")
        return redirect('academic:teacher_subject_results', subject_id=assessment.subject.id)

    # Prepopulate existing marks and remarks
    existing_grades = {
        g.student_id: g for g in Grade.objects.filter(assessment=assessment)
    }

    roster_rows = []
    for enr in enrolled_students:
        grade_obj = existing_grades.get(enr.student.user_id)
        roster_rows.append({
            'enrollment': enr,
            'marks': grade_obj.marks_obtained if grade_obj else '',
            'remarks': grade_obj.remarks if grade_obj and grade_obj.remarks else '',
        })

    context = {
        'assessment': assessment,
        'subject': assessment.subject,
        'all_subjects': all_subjects,
        'roster_rows': roster_rows,
    }
    return render(request, 'academic/enter_marks.html', context)


@login_required
def post_announcement(request, subject_id):
    """Allows an instructor to pin an alert bulletin directly to a classroom broadcast stream."""
    if request.user.role != 'teacher':
        return redirect('dashboard_home')
        
    teacher_profile = get_object_or_404(TeacherProfile, user=request.user)
    subject = get_object_or_404(Subject, id=subject_id, teacher=teacher_profile)

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')

        if title and content:
            Announcement.objects.create(
                title=title,
                content=content,
                author=request.user,
                target_classroom=subject.classroom
            )
            messages.success(request, f"Notice '{title}' successfully broadcast to {subject.classroom.name}.")
            return redirect('teacher_dashboard')
        else:
            messages.error(request, "Please populate both fields before submitting.")

    return render(request, 'academic/post_announcement.html', {'subject': subject})


# ─── BURSARY & FINANCIAL ADMINISTRATION VIEWS ───

@login_required
def admin_record_payment(request, invoice_id):
    """Enables administrators to log payments manually via the frontend ledger workspace."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    invoice = get_object_or_404(Invoice, id=invoice_id)

    if request.method == 'POST':
        amount = request.POST.get('amount_tendered')
        reference = request.POST.get('reference_number')

        if amount and reference:
            Payment.objects.create(
                invoice=invoice,
                amount_tendered=amount,
                reference_number=reference
            )
            messages.success(request, f"Successfully logged payment of ${amount} for Invoice #{invoice.id}.")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Please fill out all required transaction parameters.")

    return render(request, 'academic/admin_record_payment.html', {'invoice': invoice})


@login_required
def generate_term_invoices(request):
    """Executes automated bulk invoicing policies filtered by Year, Grade Level, and active Term."""
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('dashboard_home')

    active_term = AcademicTerm.objects.filter(is_active=True).first()
    grade_choices = FeeStructure.GRADE_CHOICES

    if request.method == 'POST':
        selected_grade = request.POST.get('grade_level')
        
        if not active_term:
            messages.error(request, "Operation aborted: No academic term is currently set as Active.")
            return redirect('admin_dashboard')

        # Locate the pricing policy statement matching the grade and current active term
        policy = FeeStructure.objects.filter(grade_level=selected_grade, term=active_term).first()
        if not policy:
            messages.error(request, f"No structured fee policy defined for {selected_grade} in {active_term.name}.")
            return redirect('admin_dashboard')

        # Retrieve all students whose class property string includes the target grade token
        target_students = StudentProfile.objects.filter(current_class__icontains=selected_grade)
        
        invoices_created = 0
        for student in target_students:
            # unique_together handles deduplication checks smoothly
            invoice, created = Invoice.objects.get_or_create(
                student=student,
                term=active_term,
                title=f"{active_term.name} Tuition - {selected_grade}",
                defaults={
                    'amount_due': policy.amount_required,
                    'due_date': active_term.invoices.first().due_date if active_term.invoices.exists() else timezone.now().date()
                }
            )
            if created:
                invoices_created += 1

        messages.success(request, f"Automation run complete: Issued {invoices_created} new statements for {selected_grade}.")
        return redirect('admin_dashboard')

    return render(request, 'academic/generate_term_invoices.html', {
        'active_term': active_term,
        'grade_choices': grade_choices
    })
