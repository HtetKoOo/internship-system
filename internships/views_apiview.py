"""Part 3: the list endpoint written by hand with APIView.

Kept for comparison. The live URLs use the generic views in views.py (Part 4).
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .access import visible_requests
from .serializers import InternshipRequestSerializer


class InternshipRequestListAPIView(APIView):
    def get(self, request):
        requests = visible_requests(request.user)
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = InternshipRequestSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
