from django.shortcuts import render
from rest_framework import generics, permissions

from .models import Profile
from .serializers import ProfileSerializer


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, created = Profile.objects.select_related("user").get_or_create(user=self.request.user)
        return profile

