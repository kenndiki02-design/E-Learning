from django.urls import path
from . import views

urlpatterns = [
    # Public pages
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('courses/', views.courses, name='courses'),
    path('course-details/<int:course_id>/', views.course_details, name='course_details'),
    path('course/enroll/<int:course_id>/', views.enroll_course, name='enroll_course'),
    path('team/', views.team, name='team'),
    
    # Authentication
    path('register/', views.register_choice, name='register_choice'),
    path('register/student/', views.student_register, name='student_register'),
    path('register/instructor/', views.instructor_register, name='instructor_register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('pending-approval/', views.pending_approval, name='pending_approval'),
    
    # Dashboards
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/instructor/', views.instructor_dashboard, name='instructor_dashboard'),
    
    # Instructor Management
    path('instructor/add-live-class/', views.add_live_class, name='add_live_class'),
    path('instructor/add-assignment/', views.add_assignment, name='add_assignment'),
    path('instructor/add-note/', views.add_note, name='add_note'),
    
    # Profiles
    path('profile/student/', views.student_profile, name='student_profile'),
    path('profile/instructor/', views.instructor_profile, name='instructor_profile'),
    
    # Admin Actions
    path('admin/approve/<int:user_id>/', views.approve_user, name='approve_user'),
    path('admin/reject/<int:user_id>/', views.reject_user, name='reject_user'),
    
    # Certificates & Completion
    path('certificate/view/<int:enrollment_id>/', views.view_certificate, name='view_certificate'),
    path('certificate/complete/<int:enrollment_id>/', views.complete_course, name='complete_course'),
]
