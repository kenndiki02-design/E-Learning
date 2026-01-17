# Quick Setup Script for Admin Approval System
# This can be run in Django shell: python manage.py shell < setup_admin.py

from base.models import User

# Auto-approve all existing users (run this once after implementing approval system)
print("Approving all existing students and instructors...")
updated = User.objects.filter(role__in=['student', 'instructor']).update(is_approved=True)
print(f"✓ Approved {updated} user(s)")

# Ensure all admin users don't need approval (though this is handled by code logic)
print("\nChecking admin users...")
admin_count = User.objects.filter(role='admin').count()
superuser_count = User.objects.filter(is_superuser=True).count()
print(f"✓ Found {admin_count} admin users and {superuser_count} superusers")
print("  (Admins automatically bypass approval checks)")

print("\nSetup complete!")
print("\nNext steps:")
print("1. New student/instructor registrations will require approval")
print("2. Visit /dashboard/admin/ to approve pending users")
print("3. Or use Django admin at /admin/ for bulk operations")
