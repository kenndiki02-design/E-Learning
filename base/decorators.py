from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def approval_required(view_func):
    """
    Decorator to require user approval for students and instructors.
    Admins are automatically approved and can access without restriction.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Allow access if user is not authenticated (will be handled by login_required)
        if not request.user.is_authenticated:
            return view_func(request, *args, **kwargs)
        
        # Allow admin users to access without approval
        if request.user.role == 'admin' or request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        
        # Check if student or instructor is approved
        if request.user.role in ['student', 'instructor'] and not request.user.is_approved:
            messages.warning(
                request, 
                'Your account is pending approval. Please wait for an administrator to approve your account.'
            )
            return redirect('pending_approval')
        
        return view_func(request, *args, **kwargs)
    
    return _wrapped_view
