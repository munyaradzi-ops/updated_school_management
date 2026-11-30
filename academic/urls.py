from django.urls import path
from . import views

# Add this single line to register the namespace!
app_name = 'academic'

urlpatterns = [
        path('finance/generate-term-billing/', views.generate_term_invoices, name='generate_term_billing'),
    path('manage/user/add/', views.admin_register_user, name='admin_register_user'),
    path('manage/classroom/add/', views.admin_create_classroom, name='admin_create_classroom'),
    path('manage/subject/add/', views.admin_create_subject, name='admin_create_subject'),
    path('manage/fee-structure/add/', views.admin_create_fee_structure, name='admin_create_fee_structure'),
    path('manage/invoice/add/', views.admin_create_invoice, name='admin_create_invoice'),

    path('attendance/take/<int:subject_id>/', views.take_attendance, name='take_attendance'),
    path('assessment/create/<int:subject_id>/', views.create_assessment, name='create_assessment'),
    path('assessment/marks/<int:assessment_id>/', views.enter_marks, name='enter_marks'),
     path('announcement/new/<int:subject_id>/', views.post_announcement, name='post_announcement'),
         # New Admin Frontend Payment Route
    path('invoice/record-payment/<int:invoice_id>/', views.admin_record_payment, name='admin_record_payment'),
    
    path('teacher/subject/<int:subject_id>/students/', views.teacher_class_students, name='teacher_class_students'),
    path('teacher/subject/<int:subject_id>/results/', views.teacher_subject_results, name='teacher_subject_results'),
    
    path('manage/resources/', views.admin_resources, name='admin_resources'),
path('manage/resources/edit/<int:resource_id>/', views.admin_edit_resource, name='admin_edit_resource'),
path('manage/resources/delete/<int:resource_id>/', views.admin_delete_resource, name='admin_delete_resource'),



]
