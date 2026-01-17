from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, StudentProfile, InstructorProfile, Course, Enrollment, LiveClass, Assignment, Note


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User Admin"""
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_approved', 'is_staff']
    list_filter = ['role', 'is_approved', 'is_staff', 'is_superuser', 'is_active']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    actions = ['approve_users', 'reject_users']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role Information', {'fields': ('role', 'phone', 'profile_picture', 'is_approved')}),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Role Information', {'fields': ('role', 'phone', 'is_approved')}),
    )
    
    @admin.action(description='Approve selected users')
    def approve_users(self, request, queryset):
        """Approve selected users"""
        updated = queryset.filter(role__in=['student', 'instructor']).update(is_approved=True)
        self.message_user(request, f'{updated} user(s) have been approved.')
    
    @admin.action(description='Reject selected users')
    def reject_users(self, request, queryset):
        """Reject/unapprove selected users"""
        updated = queryset.filter(role__in=['student', 'instructor']).update(is_approved=False)
        self.message_user(request, f'{updated} user(s) have been rejected.')


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    """Student Profile Admin"""
    list_display = ['user', 'enrollment_date']
    search_fields = ['user__username', 'user__email']
    list_filter = ['enrollment_date']


@admin.register(InstructorProfile)
class InstructorProfileAdmin(admin.ModelAdmin):
    """Instructor Profile Admin"""
    list_display = ['user', 'specialization', 'experience_years']
    search_fields = ['user__username', 'user__email', 'specialization']
    list_filter = ['experience_years']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Course Admin"""
    list_display = ['title', 'instructor', 'category', 'price', 'duration_weeks', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['title', 'description', 'instructor__username']
    date_hierarchy = 'created_at'


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    """Enrollment Admin"""
    list_display = ['student', 'course', 'enrolled_at', 'progress', 'completed']
    list_filter = ['completed', 'enrolled_at']
    search_fields = ['student__username', 'course__title']
    date_hierarchy = 'enrolled_at'


@admin.register(LiveClass)
class LiveClassAdmin(admin.ModelAdmin):
    """Live Class Admin"""
    list_display = ['title', 'course', 'instructor', 'scheduled_date', 'scheduled_time', 'duration_minutes', 'is_active']
    list_filter = ['is_active', 'scheduled_date', 'course']
    search_fields = ['title', 'course__title', 'instructor__username']
    date_hierarchy = 'scheduled_date'


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    """Assignment Admin"""
    list_display = ['title', 'course', 'instructor', 'due_date', 'total_marks', 'is_active']
    list_filter = ['is_active', 'due_date', 'course']
    search_fields = ['title', 'course__title', 'instructor__username']
    date_hierarchy = 'due_date'


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    """Note Admin"""
    list_display = ['title', 'course', 'instructor', 'is_published', 'created_at']
    list_filter = ['is_published', 'created_at', 'course']
    search_fields = ['title', 'content', 'course__title', 'instructor__username']
    date_hierarchy = 'created_at'
