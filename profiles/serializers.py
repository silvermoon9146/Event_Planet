from rest_framework import serializers

from .models import Profile


class ProfileSerializer(serializers.ModelSerializer):
    phone = serializers.ReadOnlyField(source="user.phone")
    username = serializers.ReadOnlyField(source="user.username")
    full_name = serializers.ReadOnlyField(source="user.full_name")
    role = serializers.ReadOnlyField(source="user.role")

    class Meta:
        model = Profile
        fields = (
            "id",
            "phone",
            "username",
            "full_name",
            "role",
            "email",
            "bio",
            "organization",
            "avatar",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")
