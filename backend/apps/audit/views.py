from rest_framework import generics, mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from core.permissions import IsAdmin

from .models import ActivityLog
from .serializers import ActivityLogSerializer


class TaskActivityView(generics.ListAPIView):
    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ActivityLog.objects.select_related("user", "user__profile").filter(task_id=self.kwargs["task_id"])


class ProjectActivityView(generics.ListAPIView):
    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ActivityLog.objects.select_related("user", "user__profile").filter(project_id=self.kwargs["project_id"])


class ActivityLogViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = ActivityLog.objects.select_related("user", "user__profile", "task", "project").all()
    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    http_method_names = ["get"]

