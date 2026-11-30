from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import TeacherProfile, StudentProfile

# ─── ACADEMIC YEAR & CALENDAR CONFIGURATIONS ───

class AcademicTerm(models.Model):
    """Represents a specific school term within an academic year tracking framework."""
    TERM_CHOICES = [
        ('Term 1', 'Term 1'),
        ('Term 2', 'Term 2'),
        ('Term 3', 'Term 3'),
    ]
    name = models.CharField(max_length=20, choices=TERM_CHOICES)
    year = models.PositiveIntegerField(default=2026)
    is_active = models.BooleanField(default=False)

    class Meta:
        unique_together = ('name', 'year')

    def __str__(self):
        return f"{self.name} ({self.year})"

    def save(self, *args, **kwargs):
        """Guarantees only a single calendar term is active at any given runtime point."""
        if self.is_active:
            AcademicTerm.objects.filter(is_active=True).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)


# ─── CORE INSTITUTIONAL STRUCTURAL ENTITIES ───

class Classroom(models.Model):
    """Represents a distinct class section, e.g., Grade 10-A, Grade 11-B."""
    name = models.CharField(max_length=50, unique=True)
    section = models.CharField(max_length=10, blank=True)
    room_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name


class Subject(models.Model):
    """Represents a course of study taught in the school."""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)  # e.g., MATH101
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name='subjects')
    teacher = models.ForeignKey(TeacherProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_subjects')

    def __str__(self):
        return f"{self.name} ({self.classroom.name})"


class Enrollment(models.Model):
    """Links a student to a specific classroom for an academic tracking period."""
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name='enrolled_students')
    date_enrolled = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student', 'classroom')

    def __str__(self):
        return f"{self.student.user.get_full_name() or self.student.user.username} in {self.classroom.name}"


# ─── ATTENDANCE LOGGING MODULE ───

class Attendance(models.Model):
    """Stores the daily attendance status for a student in a specific course."""
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='attendance_records')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='attendance_logs')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Present')
    remarks = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        unique_together = ('student', 'subject', 'date')

    def __str__(self):
        return f"{self.student} - {self.subject.name} - {self.date}: {self.status}"


# ─── DIGITAL GRADEBOOK MODULE ───

class Assessment(models.Model):
    """Represents a graded item, homework, or exam assigned to a class."""
    TYPE_CHOICES = [
        ('Assignment', 'Assignment / Homework'),
        ('Quiz', 'Quiz'),
        ('Midterm', 'Midterm Exam'),
        ('Final', 'Final Exam'),
    ]
    
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='assessments')
    term = models.ForeignKey(AcademicTerm, on_delete=models.SET_NULL, null=True, blank=True, related_name='assessments')
    name = models.CharField(max_length=100)
    assessment_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    instructions = models.TextField(blank=True, null=True)  # Details/questions for student work
    max_marks = models.PositiveIntegerField(default=100)
    date_issued = models.DateField()

    def __str__(self):
        return f"{self.name} - {self.subject.name} ({self.term or 'General'})"


class Grade(models.Model):
    """Stores the specific marks achieved by a student for a particular assessment."""
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='grades')
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='student_marks')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    remarks = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        unique_together = ('student', 'assessment')

    def __str__(self):
        return f"{self.student} - {self.assessment.name}: {self.marks_obtained}/{self.assessment.max_marks}"


# ─── ADVANCED FEE STRATEGY POLICIES ───

class FeeStructure(models.Model):
    """Defines global pricing profiles allocated dynamically by Year, Grade Level, and Term."""
    GRADE_CHOICES = [
        ('Grade 8', 'Grade 8'),
        ('Grade 9', 'Grade 9'),
        ('Grade 10', 'Grade 10'),
        ('Grade 11', 'Grade 11'),
        ('Grade 12', 'Grade 12'),
    ]

    title = models.CharField(max_length=150)  # e.g., "Grade 10 Standard Tuition Rule"
    grade_level = models.CharField(max_length=20, choices=GRADE_CHOICES)
    term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE, related_name='fee_structures')
    amount_required = models.DecimalField(max_digits=10, decimal_places=2)
    date_created = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('grade_level', 'term')

    def __str__(self):
        return f"{self.grade_level} - {self.term.name}: ${self.amount_required}"


# ─── ACCOUNTS STATEMENT BURSAR UTILITIES ───

class Invoice(models.Model):
    """Represents a financial bill issued to a student for tuition or utilities."""
    STATUS_CHOICES = [
        ('Unpaid', 'Unpaid'),
        ('Partially_Paid', 'Partially Paid'),
        ('Paid', 'Paid'),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='invoices')
    term = models.ForeignKey(AcademicTerm, on_delete=models.PROTECT, related_name='invoices', null=True, blank=True)
    title = models.CharField(max_length=150)  # e.g., "Term 3 Tuition Fees"
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Unpaid')
    date_issued = models.DateField(auto_now_add=True)
    due_date = models.DateField()

    @property
    def balance_outstanding(self):
        """Calculates the dynamic balance remaining on this specific invoice."""
        return self.amount_due - self.amount_paid

    class Meta:
        unique_together = ('student', 'term', 'title')

    def __str__(self):
        return f"{self.title} - {self.student.user.username} (${self.balance_outstanding} left)"


class Payment(models.Model):
    """Stores verified institutional transaction history logs handled by administration."""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    amount_tendered = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    reference_number = models.CharField(max_length=100, unique=True)

    def save(self, *args, **kwargs):
        """Overrides save method to instantly compute and update the parent invoice statuses."""
        super().save(*args, **kwargs)
        
        invoice = self.invoice
        total_payments = sum(p.amount_tendered for p in invoice.payments.all())
        invoice.amount_paid = total_payments
        
        if invoice.amount_paid >= invoice.amount_due:
            invoice.status = 'Paid'
        elif invoice.amount_paid > 0:
            invoice.status = 'Partially_Paid'
        else:
            invoice.status = 'Unpaid'
        invoice.save()

    def __str__(self):
        return f"Payment of ${self.amount_tendered} for Invoice #{self.invoice.id}"


# ─── COMMUNICATIONS NOTICEBOARD MODULE ───

class Announcement(models.Model):
    """Stores target school announcements posted by staff or teachers."""
    title = models.CharField(max_length=200)
    content = models.TextField()
    date_posted = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='announcements')
    target_classroom = models.ForeignKey(Classroom, on_delete=models.SET_NULL, null=True, blank=True, related_name='announcements')

    def __str__(self):
        target = self.target_classroom.name if self.target_classroom else "All School"
        return f"{self.title} ({target}) - {self.date_posted.strftime('%d %b %Y')}"
    
    
    
class SchoolResource(models.Model):
    """Tracks physical school assets, textbooks, lab equipment, and electronics."""
    CATEGORY_CHOICES = [
        ('Textbooks', 'Textbooks & Library'),
        ('Electronics', 'Computers & Electronics'),
        ('Laboratory', 'Science Lab Equipment'),
        ('Furniture', 'Classroom Furniture'),
        ('Sports', 'Sports & Athletics Gear'),
        ('Other', 'General Supplies'),
    ]

    CONDITION_CHOICES = [
        ('Good', 'Good / Working'),
        ('Needs_Repair', 'Needs Maintenance / Repair'),
        ('Damaged', 'Damaged / Out of Service'),
    ]

    name = models.CharField(max_length=150)  # e.g., "Form 4 Mathematics Textbooks"
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='Other')
    quantity = models.PositiveIntegerField(default=1)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='Good')
    assigned_classroom = models.ForeignKey(Classroom, on_delete=models.SET_NULL, null=True, blank=True, related_name='resources')
    assigned_teacher = models.ForeignKey(TeacherProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_resources')
    notes = models.CharField(max_length=255, blank=True, null=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (Qty: {self.quantity} - {self.get_condition_display()})"

