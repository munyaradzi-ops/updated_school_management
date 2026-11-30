from django.contrib import admin
from .models import (
    Classroom, Subject, Enrollment, Attendance, 
    Assessment, Grade, Invoice, Payment, Announcement, 
    AcademicTerm, FeeStructure
)

from .models import SchoolResource
admin.site.register(SchoolResource)


# ─── INLINE CONFIGURATIONS ───

class PaymentInline(admin.TabularInline):
    """Allows administrators to view and record payment logs inside the Invoice screen."""
    model = Payment
    extra = 1


# ─── ADMINISTRATIVE MODEL REGISTRATIONS ───

@admin.register(AcademicTerm)
class AcademicTermAdmin(admin.ModelAdmin):
    list_display = ('name', 'year', 'is_active')
    list_filter = ('year', 'is_active')
    search_fields = ('name',)


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ('title', 'grade_level', 'term', 'amount_required', 'date_created')
    list_filter = ('grade_level', 'term')
    search_fields = ('title', 'grade_level')


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('student', 'term', 'title', 'amount_due', 'amount_paid', 'status', 'due_date')
    list_filter = ('status', 'term', 'due_date')
    search_fields = ('student__user__username', 'student__user__first_name', 'student__user__last_name', 'title')
    inlines = [PaymentInline]


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'target_classroom', 'date_posted')
    list_filter = ('target_classroom', 'date_posted')
    search_fields = ('title', 'content')


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ('name', 'section', 'room_number')
    search_fields = ('name',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'classroom', 'teacher')
    list_filter = ('classroom', 'teacher')
    search_fields = ('name', 'code')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'classroom', 'date_enrolled', 'is_active')
    list_filter = ('classroom', 'is_active')


# ─── FLAT BASIC REGISTRATIONS ───

admin.site.register(Attendance)
admin.site.register(Assessment)
admin.site.register(Grade)
admin.site.register(Payment)
