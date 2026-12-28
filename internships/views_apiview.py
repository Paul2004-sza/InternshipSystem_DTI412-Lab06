# internships/views_apiview.py
# Part 3 - Explicit API implementation with APIView (low-level, manual handlers).
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import InternshipRequest
from .permissions import IsStudentOrReadOnly
from .serializers import InternshipRequestSerializer


class InternshipRequestListAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentOrReadOnly]

    def get(self, request):
        requests = InternshipRequest.objects.select_related("student__user")
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = InternshipRequestSerializer(
            data=request.data, context={"request": request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)