from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from .access import all_requests, visible_profiles
from .models import InternshipRequest, StudentProfile
from .permissions import IsReviewer, IsStudentOrReadOnly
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
    queryset = all_requests()
    serializer_class = InternshipRequestSerializer
    # Challenge C: students change only their own requests, everyone else reads.
    permission_classes = [IsStudentOrReadOnly]
    # Challenge B: ?status=APPROVED and ?search=TechCorp
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['status']
    search_fields = ['company_name']

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

    def _review(self, request, new_status):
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

    @action(detail=True, methods=['post'], url_path='approve', permission_classes=[IsReviewer])
    def approve_request(self, request, pk=None):
        return self._review(request, InternshipRequest.Status.APPROVED)

    @action(detail=True, methods=['post'], url_path='reject', permission_classes=[IsReviewer])
    def reject_request(self, request, pk=None):
        return self._review(request, InternshipRequest.Status.REJECTED)
