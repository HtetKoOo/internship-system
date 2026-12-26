from rest_framework.permissions import SAFE_METHODS, BasePermission

from .access import is_reviewer


class IsStudentOrReadOnly(BasePermission):
    """Students create and edit their own requests; other logged-in users only read."""
    message = 'Only the student who owns this request can change it.'

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.method in SAFE_METHODS or not is_reviewer(request.user)

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.student_id == request.user.pk


class IsReviewer(BasePermission):
    """Lecturers and admins, for the approve and reject actions."""
    message = 'Only lecturers and admins can review requests.'

    def has_permission(self, request, view):
        return request.user.is_authenticated and is_reviewer(request.user)
