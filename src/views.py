import asyncio
import time

from rest_framework import serializers
from rest_framework.mixins import CreateModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from src.services import EmailFilterService


class EmailSerializer(serializers.Serializer):
    emails = serializers.ListField(child=serializers.EmailField())


class EmailViewSet(GenericViewSet, CreateModelMixin):
    serializer_class = EmailSerializer
    permission_classes = []
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        emails = serializer.validated_data['emails']

        service = EmailFilterService()
        first_filter_class = service.set_next_filter()
        filtered_emails = asyncio.run(service.execute(emails, first_filter_class))

        return Response({"emails": filtered_emails}, status=200)
