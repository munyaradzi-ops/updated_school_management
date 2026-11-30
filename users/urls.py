from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Map the completely empty root URL path directly to our dashboard redirect logic
    path('', views.dashboard_redirect, name='home_redirect'), 
    
    # Auth Routes
    path('login/', views.CustomLoginView.as_view(), name='login'),
   path('logout/', views.custom_logout_view, name='logout'),
   
       # Admin Students Directory Sub-Page
    path('dashboard/admin/students/', views.admin_students, name='admin_students'),

    
    # Redirection Engine
    path('dashboard/', views.dashboard_redirect, name='dashboard_home'),
    
        # Teacher Management Sub-Pages
    path('dashboard/admin/teachers/', views.admin_teachers, name='admin_teachers'),
    path('dashboard/admin/teachers/edit/<int:user_id>/', views.admin_edit_teacher, name='admin_edit_teacher'),
    path('dashboard/admin/teachers/delete/<int:user_id>/', views.admin_delete_teacher, name='admin_delete_teacher'),

        # Admin Announcements Sub-Pages
    path('dashboard/admin/announcements/', views.admin_announcements, name='admin_announcements'),
    path('dashboard/admin/announcements/delete/<int:announcement_id>/', views.admin_delete_announcement, name='admin_delete_announcement'),

    
        # Admin Sub-Pages
    path('dashboard/admin/finance/', views.admin_finance, name='admin_finance'),
    path('dashboard/admin/reports/', views.admin_reports, name='admin_reports'),
    path('dashboard/admin/enrollment/', views.admin_enrollment, name='admin_enrollment'),

    # Student Sub-Pages
    path('dashboard/student/grades/', views.student_grades, name='student_grades'),
    path('dashboard/student/fees/', views.student_fees, name='student_fees'),

    # Teacher Sub-Pages
    path('dashboard/teacher/notices/', views.teacher_notices, name='teacher_notices'),

    
    # Dedicated Portals
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    
     path('dashboard/admin/report/students/', views.export_student_roster_csv, name='report_students'),
    path('dashboard/admin/report/balances/', views.export_fee_balances_csv, name='report_balances'),
        path('dashboard/parent/', views.parent_dashboard, name='parent_dashboard'),
    # New Admin Announcement Path
    path('dashboard/admin/announcement/new/', views.admin_post_announcement, name='admin_post_announcement'),

]
