from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import UserProfile


User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name", "email", "role", "avatar_url")

    def get_role(self, obj):
        profile = getattr(obj, "profile", None)
        return getattr(profile, "role", "user")

    def get_avatar_url(self, obj):
        profile = getattr(obj, "profile", None)
        return getattr(profile, "avatar_url", None)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField()

    class Meta:
        model = User
        fields = ("username", "email", "password", "first_name", "last_name")

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value.lower()

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserSerializer(UserSummarySerializer):
    class Meta(UserSummarySerializer.Meta):
        fields = ("id", "username", "email", "first_name", "last_name", "role", "avatar_url")


class MeUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    avatar_url = serializers.URLField(max_length=500, required=False, allow_blank=True, allow_null=True)

    def update(self, instance, validated_data):
        avatar_url = validated_data.pop("avatar_url", serializers.empty)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save(update_fields=list(validated_data.keys()) or None)

        if avatar_url is not serializers.empty:
            profile = getattr(instance, "profile", None)
            if profile:
                profile.avatar_url = avatar_url or None
                profile.save(update_fields=["avatar_url", "updated_at"])
        return instance


class UserAdminSerializer(UserSerializer):
    role = serializers.ChoiceField(choices=UserProfile.Role.choices, required=False)
    is_active = serializers.BooleanField(required=False)

    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ("is_active",)

    def update(self, instance, validated_data):
        role = validated_data.pop("role", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        if validated_data:
            instance.save(update_fields=list(validated_data.keys()))

        if role is not None:
            profile = getattr(instance, "profile", None)
            if profile is None:
                profile, _ = UserProfile.objects.get_or_create(user=instance)
            profile.role = role
            profile.save(update_fields=["role", "updated_at"])
        return instance

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation["role"] = getattr(getattr(instance, "profile", None), "role", "user")
        return representation
