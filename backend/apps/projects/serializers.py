from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer

from .models import Project


class ProjectListSerializer(serializers.ModelSerializer):
    owner = UserSummarySerializer(read_only=True)

    class Meta:
        model = Project
        fields = ("id", "name", "key", "description", "owner", "created_at", "updated_at")


class ProjectSerializer(ProjectListSerializer):
    owner_id = serializers.IntegerField(source="owner.id", read_only=True)

    class Meta(ProjectListSerializer.Meta):
        fields = ProjectListSerializer.Meta.fields + ("owner_id",)

    def validate_key(self, value):
        return value.upper()

