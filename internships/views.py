from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from .access import is_reviewer, visible_profiles, visible_requests
from .models import InternshipRequest, StudentProfile
from .serializers import InternshipRequestSerializer, StudentProfileSerializer


class StudentProfileViewSet(viewsets.ModelViewSet):
    serializer_class = StudentProfileSerializer

    def get_queryset(self):
        return visible_profiles(self.request.user)

    def perform_create(self, serializer):
        if StudentProfile.objects.filter(user=self.request.user).exists():
            raise ValidationError({'detail': 'You already have a student profile.'})
        serializer.save(user=self.request.user)


class InternshipRequestViewSet(viewsets.ModelViewSet):
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        queryset = visible_requests(self.request.user)
        # Lab 06: /api/v1/requests/?status=APPROVED
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param.upper())
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

    def _review(self, request, new_status):
        if not is_reviewer(request.user):
            raise PermissionDenied('Only lecturers and admins can review requests.')
        item = self.get_object()
        if item.status != InternshipRequest.Status.PENDING:
            raise ValidationError({'detail': 'This request has already been reviewed.'})
        item.status = new_status
        item.reviewer = request.user
        item.save()
        return Response({
            'message': f'Internship request successfully {new_status.lower()}.',
            'data': self.get_serializer(item).data,
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='approve')
    def approve_request(self, request, pk=None):
        return self._review(request, InternshipRequest.Status.APPROVED)

    @action(detail=True, methods=['post'], url_path='reject')
    def reject_request(self, request, pk=None):
        return self._review(request, InternshipRequest.Status.REJECTED)
