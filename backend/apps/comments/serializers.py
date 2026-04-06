from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer

from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    author = UserSummarySerializer(read_only=True)
    task_id = serializers.IntegerField(source="task.id", read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "task_id", "author", "content", "created_at", "updated_at")

