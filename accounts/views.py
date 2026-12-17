from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from internships.models import InternshipRequest
from .forms import StudentRegistrationForm, ProfileForm, InternshipRequestForm


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.username}!"
            )

            return redirect('dashboard')

        messages.error(
            request,
            "Invalid username or password."
        )

    else:
        form = AuthenticationForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


@login_required
@require_POST
def user_logout(request):
    logout(request)

    messages.info(
        request,
        "You have been logged out."
    )

    return redirect('login')


@login_required
def dashboard(request):
    user = request.user
    if user.is_staff or user.is_superuser or user.groups.filter(name='Admin').exists():
        role = 'Admin'
        requests = InternshipRequest.objects.select_related('student', 'reviewer').all()
        users = get_user_model().objects.prefetch_related('groups').all()
    elif user.groups.filter(name='Lecturer').exists():
        role = 'Lecturer'
        requests = InternshipRequest.objects.select_related('student', 'reviewer').all()
        users = []
    else:
        role = 'Student'
        requests = InternshipRequest.objects.filter(student=user)
        users = []
    return render(
        request,
        'accounts/dashboard.html',
        {'user': user, 'role': role, 'internship_requests': requests, 'users': users}
    )

@login_required
def lecturer_dashboard(request):

    is_lecturer = request.user.groups.filter(
        name='Lecturer'
    ).exists()

    if not (is_lecturer or request.user.is_staff or request.user.groups.filter(name='Admin').exists()):
        raise PermissionDenied

    requests = InternshipRequest.objects.select_related('student').all()
    return render(request, 'accounts/lecturer_dashboard.html', {'requests': requests})


def _is_reviewer(user):
    return user.is_staff or user.groups.filter(name__in=('Lecturer', 'Admin')).exists()


def _is_admin(user):
    return user.is_staff or user.is_superuser or user.groups.filter(name='Admin').exists()


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        student_group, _ = Group.objects.get_or_create(name='Student')
        user.groups.add(student_group)
        login(request, user)
        messages.success(request, 'Your student account has been created.')
        return redirect('dashboard')
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def internship_request_create(request):
    if request.user.groups.filter(name__in=('Lecturer', 'Admin')).exists() or request.user.is_staff:
        raise PermissionDenied
    form = InternshipRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        item = form.save(commit=False)
        item.student = request.user
        item.save()
        messages.success(request, 'Internship request submitted for review.')
        return redirect('dashboard')
    return render(request, 'accounts/internship_request_form.html', {'form': form})


@login_required
@require_POST
def review_internship_request(request, pk):
    if not _is_reviewer(request.user):
        raise PermissionDenied
    item = get_object_or_404(InternshipRequest, pk=pk)
    decision = request.POST.get('decision')
    if decision not in (InternshipRequest.Status.APPROVED, InternshipRequest.Status.REJECTED):
        raise PermissionDenied
    if item.status == InternshipRequest.Status.PENDING:
        item.status = decision
        item.reviewer = request.user
        item.review_note = request.POST.get('review_note', '').strip()
        item.save(update_fields=('status', 'reviewer', 'review_note', 'updated_at'))
        messages.success(request, f'Request {item.get_status_display().lower()}.')
    return redirect('dashboard')


@login_required
def admin_dashboard(request):
    if not _is_admin(request.user):
        raise PermissionDenied
    return redirect('dashboard')


@login_required
@require_POST
def assign_user_role(request, user_id):
    if not _is_admin(request.user):
        raise PermissionDenied
    target = get_object_or_404(get_user_model(), pk=user_id)
    role = request.POST.get('role')
    if role not in ('Student', 'Lecturer', 'Admin'):
        raise PermissionDenied
    if target.pk == request.user.pk and role != 'Admin' and not request.user.is_superuser:
        raise PermissionDenied
    role_group, _ = Group.objects.get_or_create(name=role)
    target.groups.remove(*Group.objects.filter(name__in=('Student', 'Lecturer', 'Admin')))
    target.groups.add(role_group)
    messages.success(request, f'{target.username} is now assigned the {role} role.')
    return redirect('dashboard')
