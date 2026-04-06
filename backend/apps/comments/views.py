from django.shortcuts import get_object_or_404
from rest_framework import generics, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import log_activity
from apps.tasks.models import Task
from core.permissions import is_admin_user

from .models import Comment
from .serializers import CommentSerializer


class TaskCommentListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CommentSerializer

    def get_task(self):
        return get_object_or_404(Task, pk=self.kwargs["task_id"])

    def get_queryset(self):
        return Comment.objects.select_related("author", "author__profile").filter(task_id=self.kwargs["task_id"])

    def perform_create(self, serializer):
        task = self.get_task()
        comment = serializer.save(task=task, author=self.request.user)
        log_activity(
            user=self.request.user,
            action="commented",
            task=task,
            project=task.project,
            new_value=comment.content,
        )


class CommentViewSet(viewsets.GenericViewSet):
    queryset = Comment.objects.select_related("author", "author__profile", "task", "task__project").all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch", "delete"]

    def partial_update(self, request, *args, **kwargs):
        comment = self.get_object()
        if comment.author != request.user:
            self.permission_denied(request, message="Only the author can edit this comment.")
        serializer = self.get_serializer(comment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        comment = self.get_object()
        if not (comment.author == request.user or is_admin_user(request.user)):
            self.permission_denied(request, message="You do not have permission to delete this comment.")
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

