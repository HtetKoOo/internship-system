from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class InternshipRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='internships'
    )
    company_name = models.CharField(max_length=200)
    position = models.CharField(max_length=150)
    description = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='reviewed_internship_requests'
    )
    review_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.company_name} - {self.student.username}'

    @property
    def student_detail(self):
        # None when the student has not created a profile yet.
        return getattr(self.student, 'student_profile', None)

    def clean(self):
        # Used by the HTML form and the admin; the API checks this in its serializer.
        if self.start_date and self.end_date and self.start_date >= self.end_date:
            raise ValidationError({'end_date': 'End date must be after the start date.'})

class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='student_profile'
    )
    student_id = models.CharField(max_length=20, unique=True)
    gpa = models.DecimalField(max_digits=3, decimal_places=2)
    major = models.CharField(max_length=100)

    def __str__(self):
        return f'{self.student_id} - {self.user.get_full_name()}'