from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from core.permissions import is_admin_user

from .models import Project
from .serializers import ProjectListSerializer, ProjectSerializer


class ProjectViewSet(ModelViewSet):
    queryset = Project.objects.select_related("owner", "owner__profile").all()
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete"]

    def get_serializer_class(self):
        if self.action == "list":
            return ProjectListSerializer
        return ProjectSerializer

    def get_permissions(self):
        return super().get_permissions()

    def perform_create(self, serializer):
        if not is_admin_user(self.request.user):
            self.permission_denied(self.request, message="Only admins can create projects.")
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        project = serializer.instance
        if not (is_admin_user(self.request.user) or project.owner == self.request.user):
            self.permission_denied(self.request, message="You do not have permission to edit this project.")
        serializer.save()

    def perform_destroy(self, instance):
        if not is_admin_user(self.request.user):
            self.permission_denied(self.request, message="Only admins can delete projects.")
        instance.delete()

