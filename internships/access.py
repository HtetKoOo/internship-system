from .models import InternshipRequest, StudentProfile


def is_reviewer(user):
    return user.is_staff or user.groups.filter(name__in=('Lecturer', 'Admin')).exists()


def all_requests():
    return (InternshipRequest.objects
            .select_related('student__student_profile__user')
            .prefetch_related('student__groups'))


def visible_requests(user):
    """Lab 05 role rules: reviewers see every request, students only their own."""
    requests = all_requests()
    return requests if is_reviewer(user) else requests.filter(student=user)


def visible_profiles(user):
    profiles = StudentProfile.objects.select_related('user').order_by('id')
    return profiles if is_reviewer(user) else profiles.filter(user=user)
