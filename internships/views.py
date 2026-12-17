from rest_framework import generics

from .access import visible_requests
from .serializers import InternshipRequestSerializer


# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        queryset = visible_requests(self.request.user)
        # Challenge B: /api/v1/internships/?status=APPROVED
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status.upper())
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        return visible_requests(self.request.user)
