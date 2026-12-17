from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import InternshipRequest


class StudentSerializer(serializers.ModelSerializer):
    """Challenge A: student details nested inside each internship request."""
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'role']

    def get_role(self, user):
        # Roles are stored as Django groups (Lab 05), not as a field on the user.
        groups = {group.name for group in user.groups.all()}
        if user.is_staff or user.is_superuser or 'Admin' in groups:
            return 'Admin'
        if 'Lecturer' in groups:
            return 'Lecturer'
        return 'Student'


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Read-only: the view sets the student from the logged-in user.
    student = StudentSerializer(read_only=True)
    student_username = serializers.ReadOnlyField(source='student.username')

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_username', 'company_name', 'position',
                  'start_date', 'end_date', 'status', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']

    def validate(self, attrs):
        """Challenge C: start_date must be strictly earlier than end_date."""
        # A PATCH may send only one date, so fall back to the saved value.
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and start >= end:
            raise serializers.ValidationError(
                {'end_date': 'End date must be after the start date.'}
            )
        return attrs
