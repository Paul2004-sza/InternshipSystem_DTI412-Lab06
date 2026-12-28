# internships/permissions.py
from rest_framework.permissions import SAFE_METHODS, BasePermission


def is_admin(user):
    return user.is_staff or user.role == user.Role.ADMIN


def is_student(user):
    return user.role == user.Role.STUDENT


class IsStudentOrReadOnly(BasePermission):
    """Challenge C.

    * Every logged-in user can read.
    * Students can create, and can edit or delete only what they own.
    * Admins keep full access.
    * Everyone else (for example supervisors) is read-only.
    """

    message = "You can only create or change your own records."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return request.method in SAFE_METHODS or is_student(user) or is_admin(user)

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS or is_admin(request.user):
            return True
        # A StudentProfile has .user; an InternshipRequest has .student.user
        owner_id = obj.user_id if hasattr(obj, "user_id") else obj.student.user_id
        return owner_id == request.user.id


class IsSupervisorOrAdmin(BasePermission):
    """Only supervisors and admins may approve or reject a request."""

    message = "Only a supervisor or admin can approve or reject requests."

    def has_permission(self, request, view):
        user = request.user
        return is_admin(user) or user.role == user.Role.SUPERVISOR