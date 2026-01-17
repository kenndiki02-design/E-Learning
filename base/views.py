from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from .forms import (
    StudentRegistrationForm, InstructorRegistrationForm, UserUpdateForm, 
    StudentProfileUpdateForm, InstructorProfileUpdateForm,
    LiveClassForm, AssignmentForm, NoteForm
)
from .models import User, Course, Enrollment, LiveClass, Assignment, Note
from .decorators import approval_required


# Public Pages
def index(request):
    """Home page"""
    latest_courses = Course.objects.filter(is_active=True).select_related('instructor').order_by('-created_at')
    return render(request, 'base/index.html', {'courses': latest_courses})


def about(request):
    """About page"""
    return render(request, 'base/about.html')


def courses(request):
    """Courses page"""
    all_courses = Course.objects.filter(is_active=True).select_related('instructor')
    return render(request, 'base/courses.html', {'courses': all_courses})


def course_details(request, course_id):
    """Course details page"""
    course = get_object_or_404(Course, id=course_id, is_active=True)
    is_enrolled = False
    if request.user.is_authenticated and request.user.role == 'student':
        is_enrolled = Enrollment.objects.filter(student=request.user, course=course).exists()
    
    context = {
        'course': course,
        'is_enrolled': is_enrolled,
    }
    return render(request, 'base/course-details.html', context)


@login_required
@approval_required
def enroll_course(request, course_id):
    """Enroll a student in a course"""
    if not request.user.is_student:
        messages.error(request, 'Only students can enroll in courses.')
        return redirect('courses')
    
    course = get_object_or_404(Course, id=course_id, is_active=True)
    
    # Check if already enrolled
    if Enrollment.objects.filter(student=request.user, course=course).exists():
        messages.info(request, f'You are already enrolled in {course.title}.')
        return redirect('student_dashboard')
    
    # Create enrollment
    Enrollment.objects.create(student=request.user, course=course)
    messages.success(request, f'Successfully enrolled in {course.title}!')
    return redirect('student_dashboard')


def team(request):
    """Team/Trainers page"""
    return render(request, 'base/team.html')


def contact(request):
    """Contact page"""
    return render(request, 'base/contact.html')


# Authentication Views
def register_choice(request):
    """Choose registration type"""
    return render(request, 'base/auth/register_choice.html')


def student_register(request):
    """Student registration"""
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Your account is pending admin approval.')
            return redirect('pending_approval')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentRegistrationForm()
    return render(request, 'base/auth/student_register.html', {'form': form})


def instructor_register(request):
    """Instructor registration"""
    if request.method == 'POST':
        form = InstructorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Your account is pending admin approval.')
            return redirect('pending_approval')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = InstructorRegistrationForm()
    return render(request, 'base/auth/instructor_register.html', {'form': form})


def user_login(request):
    """User login"""
    if request.user.is_authenticated:
        # Redirect to appropriate dashboard
        if request.user.is_superuser or request.user.is_admin:
            return redirect('admin_dashboard')
        elif request.user.is_student:
            return redirect('student_dashboard')
        elif request.user.is_instructor:
            return redirect('instructor_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Check if user needs approval
            if user.role in ['student', 'instructor'] and not user.is_approved:
                messages.warning(request, 'Your account is pending admin approval.')
                return redirect('pending_approval')
            
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            
            # Redirect based on role
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            elif user.is_superuser or user.is_admin:
                return redirect('admin_dashboard')
            elif user.is_student:
                return redirect('student_dashboard')
            elif user.is_instructor:
                return redirect('instructor_dashboard')
            else:
                return redirect('index')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'base/auth/login.html')


def user_logout(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('index')


# Dashboard Views
@login_required
def pending_approval(request):
    """Page shown to users awaiting approval"""
    if request.user.is_approved or request.user.role == 'admin' or request.user.is_superuser:
        # If already approved, redirect to appropriate dashboard
        if request.user.is_admin or request.user.is_superuser:
            return redirect('admin_dashboard')
        elif request.user.is_student:
            return redirect('student_dashboard')
        elif request.user.is_instructor:
            return redirect('instructor_dashboard')
    
    return render(request, 'base/auth/pending_approval.html')


@login_required
def admin_dashboard(request):
    """Admin dashboard"""
    if not (request.user.is_superuser or request.user.is_admin):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('index')
    
    context = {
        'total_students': User.objects.filter(role='student').count(),
        'total_instructors': User.objects.filter(role='instructor').count(),
        'total_courses': Course.objects.count(),
        'total_enrollments': Enrollment.objects.count(),
        'recent_students': User.objects.filter(role='student').order_by('-date_joined')[:5],
        'recent_courses': Course.objects.order_by('-created_at')[:5],
        'pending_users': User.objects.filter(role__in=['student', 'instructor'], is_approved=False).order_by('-date_joined'),
        'pending_count': User.objects.filter(role__in=['student', 'instructor'], is_approved=False).count(),
    }
    return render(request, 'base/dashboards/admin_dashboard.html', context)


@login_required
@approval_required
def student_dashboard(request):
    """Student dashboard"""
    if not request.user.is_student:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('index')
    
    enrollments = Enrollment.objects.filter(student=request.user).select_related('course', 'course__instructor')
    available_courses = Course.objects.filter(is_active=True).exclude(
        id__in=enrollments.values_list('course_id', flat=True)
    )
    
    context = {
        'enrollments': enrollments,
        'available_courses': available_courses[:6],
        'total_enrolled': enrollments.count(),
        'completed_courses': enrollments.filter(completed=True).count(),
    }
    return render(request, 'base/dashboards/student_dashboard.html', context)


@login_required
@approval_required
def instructor_dashboard(request):
    """Instructor dashboard"""
    if not request.user.is_instructor:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('index')
    
    courses = Course.objects.filter(instructor=request.user).annotate(
        student_count=Count('enrollments')
    )
    
    context = {
        'courses': courses,
        'total_courses': courses.count(),
        'total_students': Enrollment.objects.filter(course__instructor=request.user).values('student').distinct().count(),
        'total_live_classes': LiveClass.objects.filter(instructor=request.user).count(),
        'total_assignments': Assignment.objects.filter(instructor=request.user).count(),
        'total_notes': Note.objects.filter(instructor=request.user).count(),
        'upcoming_live_classes': LiveClass.objects.filter(instructor=request.user, is_active=True).order_by('scheduled_date', 'scheduled_time')[:5],
    }
    return render(request, 'base/dashboards/instructor_dashboard.html', context)


@login_required
@approval_required
def add_live_class(request):
    """View for instructors to add a live class"""
    if not request.user.is_instructor:
        messages.error(request, 'Only instructors can add live classes.')
        return redirect('index')
    
    if request.method == 'POST':
        form = LiveClassForm(request.POST, instructor=request.user)
        if form.is_valid():
            live_class = form.save(commit=False)
            live_class.instructor = request.user
            live_class.save()
            messages.success(request, 'Live class scheduled successfully!')
            return redirect('instructor_dashboard')
    else:
        form = LiveClassForm(instructor=request.user)
    
    return render(request, 'base/instructor/add_live_class.html', {'form': form})


@login_required
@approval_required
def add_assignment(request):
    """View for instructors to add an assignment"""
    if not request.user.is_instructor:
        messages.error(request, 'Only instructors can add assignments.')
        return redirect('index')
    
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES, instructor=request.user)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.instructor = request.user
            assignment.save()
            messages.success(request, 'Assignment added successfully!')
            return redirect('instructor_dashboard')
    else:
        form = AssignmentForm(instructor=request.user)
    
    return render(request, 'base/instructor/add_assignment.html', {'form': form})


@login_required
@approval_required
def add_note(request):
    """View for instructors to add notes"""
    if not request.user.is_instructor:
        messages.error(request, 'Only instructors can add notes.')
        return redirect('index')
    
    if request.method == 'POST':
        form = NoteForm(request.POST, request.FILES, instructor=request.user)
        if form.is_valid():
            note = form.save(commit=False)
            note.instructor = request.user
            note.save()
            messages.success(request, 'Note added successfully!')
            return redirect('instructor_dashboard')
    else:
        form = NoteForm(instructor=request.user)
    
    return render(request, 'base/instructor/add_note.html', {'form': form})


@login_required
@approval_required
def student_profile(request):
    """Student profile view and edit"""
    if not request.user.is_student:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('index')
    
    # Get or create student profile
    try:
        profile = request.user.student_profile
    except:
        from .models import StudentProfile
        profile = StudentProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = StudentProfileUpdateForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('student_profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = StudentProfileUpdateForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'base/dashboards/student_profile.html', context)


@login_required
@approval_required
def instructor_profile(request):
    """Instructor profile view and edit"""
    if not request.user.is_instructor:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('index')
    
    # Get or create instructor profile
    try:
        profile = request.user.instructor_profile
    except:
        from .models import InstructorProfile
        profile = InstructorProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = InstructorProfileUpdateForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('instructor_profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = InstructorProfileUpdateForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'base/dashboards/instructor_profile.html', context)


# Admin Actions
@login_required
def approve_user(request, user_id):
    """Approve a user account (admin only)"""
    if not (request.user.is_superuser or request.user.is_admin):
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('index')
    
    if request.method == 'POST':
        try:
            user = User.objects.get(id=user_id)
            if user.role in ['student', 'instructor']:
                user.is_approved = True
                user.save()
                messages.success(request, f'{user.get_full_name|default:user.username} has been approved.')
            else:
                messages.error(request, 'Only students and instructors require approval.')
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
    
    return redirect('admin_dashboard')


@login_required
def reject_user(request, user_id):
    """Reject/unapprove a user account (admin only)"""
    if not (request.user.is_superuser or request.user.is_admin):
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('index')
    
    if request.method == 'POST':
        try:
            user = User.objects.get(id=user_id)
            if user.role in ['student', 'instructor']:
                user.is_approved = False
                user.save()
                messages.warning(request, f'{user.get_full_name|default:user.username} has been rejected/unapproved.')
            else:
                messages.error(request, 'Only students and instructors require approval.')
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
    
    return redirect('admin_dashboard')


# Certificate Views
@login_required
@approval_required
def view_certificate(request, enrollment_id):
    """View and download course completion certificate"""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, student=request.user)
    
    if not enrollment.completed:
        messages.error(request, "You haven't completed this course yet.")
        return redirect('student_dashboard')
    
    # Ensure completed_at is set if course is completed
    if not enrollment.completed_at:
        enrollment.completed_at = timezone.now()
        enrollment.save()
        
    context = {
        'enrollment': enrollment,
    }
    return render(request, 'base/certificates/certificate.html', context)


@login_required
@approval_required
def complete_course(request, enrollment_id):
    """Mark a course as completed (for testing and manual completion)"""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, student=request.user)
    
    if not enrollment.completed:
        enrollment.completed = True
        enrollment.progress = 100
        enrollment.completed_at = timezone.now()
        enrollment.save()
        messages.success(request, f"Congratulations! You have completed {enrollment.course.title}!")
    
    return redirect('view_certificate', enrollment_id=enrollment.id)
