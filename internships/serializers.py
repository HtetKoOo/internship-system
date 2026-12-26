from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import InternshipRequest, StudentProfile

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

class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'student_id', 'full_name', 'email', 'gpa', 'major']

    def validate_gpa(self, value):
        if value < 2:
            raise serializers.ValidationError(
                'GPA must be at least 2.00 to apply for an internship.'
            )
        return value

class NestedStudentProfileSerializer(StudentProfileSerializer):
    """Profile sent inside an internship request (Lab 07 Challenge A)."""
    class Meta(StudentProfileSerializer.Meta):
        # The default unique check would reject students re-sending their own ID.
        # InternshipRequestSerializer.validate_student_detail() checks it instead.
        extra_kwargs = {'student_id': {'validators': []}}


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Read-only: the view sets the student from the logged-in user.
    student = StudentSerializer(read_only=True)
    student_username = serializers.ReadOnlyField(source='student.username')
    # Writable: creates or updates the student's own profile. Optional.
    student_detail = NestedStudentProfileSerializer(required=False)

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_username', 'student_detail',
                  'company_name', 'position', 'start_date', 'end_date',
                  'status', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']

    def validate_student_detail(self, value):
        user = self.instance.student if self.instance else self.context['request'].user
        if not StudentProfile.objects.filter(user=user).exists():
            # A PATCH may leave fields out, but a new profile needs all of them.
            missing = [name for name in ('student_id', 'gpa', 'major') if name not in value]
            if missing:
                raise serializers.ValidationError(
                    {name: ['This field is required.'] for name in missing}
                )
        taken = StudentProfile.objects.filter(student_id=value.get('student_id')).exclude(user=user)
        if taken.exists():
            raise serializers.ValidationError(
                {'student_id': ['student profile with this student id already exists.']}
            )
        return value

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

    @transaction.atomic
    def create(self, validated_data):
        profile_data = validated_data.pop('student_detail', None)
        internship_request = super().create(validated_data)
        self._save_profile(internship_request.student, profile_data)
        return internship_request

    @transaction.atomic
    def update(self, instance, validated_data):
        profile_data = validated_data.pop('student_detail', None)
        instance = super().update(instance, validated_data)
        self._save_profile(instance.student, profile_data)
        return instance

    def _save_profile(self, student, profile_data):
        if profile_data:
            profile, _ = StudentProfile.objects.update_or_create(user=student, defaults=profile_data)
            student.student_profile = profile  # so the response shows the new values
