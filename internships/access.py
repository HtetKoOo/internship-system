from .models import InternshipRequest


def visible_requests(user):
    """Lab 05 role rules: reviewers see every request, students only their own."""
    requests = (InternshipRequest.objects
                .select_related('student')
                .prefetch_related('student__groups'))
    if user.is_staff or user.groups.filter(name__in=('Lecturer', 'Admin')).exists():
        return requests
    return requests.filter(student=user)
