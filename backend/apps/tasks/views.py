from __future__ import annotations

from django.db import transaction
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.projects.models import Project
from core.permissions import is_admin_user

from .filters import TaskFilter
from .models import Label, Sprint, Task
from .serializers import BoardSerializer, LabelSerializer, SprintSerializer, TaskListSerializer, TaskSerializer


def task_queryset():
    return Task.objects.select_related(
        "project",
        "assignee",
        "assignee__profile",
        "reporter",
        "reporter__profile",
        "sprint",
        "parent_task",
    ).prefetch_related("labels", "subtasks", "subtasks__assignee__profile", "subtasks__sprint", "subtasks__labels")


class ProjectTaskListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = TaskFilter
    search_fields = ("title", "description")
    ordering_fields = (
        "title",
        "created_at",
        "updated_at",
        "due_date",
        "priority",
        "status",
        "position",
        "assignee__username",
        "estimated_hours",
        "logged_hours",
        "sprint__name",
    )
    ordering = ("position", "-created_at")

    def get_project(self):
        return get_object_or_404(Project, pk=self.kwargs["project_id"])

    def get_queryset(self):
        queryset = task_queryset().filter(project_id=self.kwargs["project_id"])
        parent_task_id = self.request.query_params.get("parent_task_id")
        if parent_task_id:
            return queryset.filter(parent_task_id=parent_task_id)
        return queryset.filter(parent_task__isnull=True)

    def get_serializer_class(self):
        if self.request.method == "GET":
            return TaskListSerializer
        return TaskSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["project"] = self.get_project()
        return context

    def perform_create(self, serializer):
        project = self.get_project()
        serializer.save(project=project, reporter=self.request.user)


class TaskViewSet(viewsets.GenericViewSet):
    queryset = task_queryset()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete"]

    def retrieve(self, request, *args, **kwargs):
        task = self.get_object()
        serializer = self.get_serializer(task)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        task = self.get_object()
        if not self._can_modify(task):
            self.permission_denied(request, message="You do not have permission to update this task.")
        serializer = self.get_serializer(task, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        task = self.get_object()
        if not (is_admin_user(request.user) or task.reporter == request.user):
            self.permission_denied(request, message="You do not have permission to delete this task.")
        task._actor = request.user
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["patch"])
    def reorder(self, request, pk=None):
        task = self.get_object()
        new_status = request.data.get("status", task.status)
        new_position = int(request.data.get("position", task.position))
        old_status = task.status

        if new_status not in Task.Status.values:
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            source_tasks = list(
                Task.objects.filter(project=task.project, status=old_status)
                .exclude(pk=task.pk)
                .order_by("position", "id")
            )
            self._normalize_positions(source_tasks)

            if new_status == old_status:
                target_tasks = source_tasks
            else:
                target_tasks = list(
                    Task.objects.filter(project=task.project, status=new_status)
                    .exclude(pk=task.pk)
                    .order_by("position", "id")
                )
                self._normalize_positions(target_tasks)

            new_position = max(0, min(new_position, len(target_tasks)))
            target_tasks.insert(new_position, task)

            for index, item in enumerate(target_tasks):
                if item.pk == task.pk:
                    task.status = new_status
                    task.position = index
                    task._actor = request.user
                    task.save(update_fields=["status", "position", "updated_at"])
                elif item.position != index:
                    Task.objects.filter(pk=item.pk).update(position=index)

        serializer = self.get_serializer(task)
        return Response(serializer.data)

    def _can_modify(self, task: Task) -> bool:
        return bool(
            is_admin_user(self.request.user)
            or task.reporter == self.request.user
            or task.assignee == self.request.user
        )

    @staticmethod
    def _normalize_positions(tasks):
        for index, item in enumerate(tasks):
            if item.position != index:
                Task.objects.filter(pk=item.pk).update(position=index)
                item.position = index


class BoardView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BoardSerializer

    def get(self, request, project_id):
        tasks = task_queryset().filter(project_id=project_id, parent_task__isnull=True).order_by("position", "-created_at")
        grouped = {
            "open": [],
            "in_progress": [],
            "blocked": [],
            "resolved": [],
        }
        for task in tasks:
            grouped[task.status].append(task)

        serializer = self.get_serializer(grouped)
        return Response(serializer.data)


class ProjectLabelListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LabelSerializer

    def get_project(self):
        return get_object_or_404(Project, pk=self.kwargs["project_id"])

    def get_queryset(self):
        return Label.objects.filter(project_id=self.kwargs["project_id"]).order_by("name")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["project"] = self.get_project()
        return context

    def perform_create(self, serializer):
        if not is_admin_user(self.request.user):
            self.permission_denied(self.request, message="Only admins can create labels.")
        serializer.save(project=self.get_project())


class LabelViewSet(viewsets.GenericViewSet):
    queryset = Label.objects.select_related("project").all()
    serializer_class = LabelSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["delete"]

    def destroy(self, request, *args, **kwargs):
        label = self.get_object()
        if not is_admin_user(request.user):
            self.permission_denied(request, message="Only admins can delete labels.")
        label.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectSprintListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = SprintSerializer

    def get_project(self):
        return get_object_or_404(Project, pk=self.kwargs["project_id"])

    def get_queryset(self):
        return Sprint.objects.filter(project_id=self.kwargs["project_id"]).order_by("start_date", "name")

    def perform_create(self, serializer):
        project = self.get_project()
        if not (is_admin_user(self.request.user) or project.owner == self.request.user):
            self.permission_denied(self.request, message="You do not have permission to manage sprints for this project.")
        serializer.save(project=project)


class SprintViewSet(viewsets.GenericViewSet):
    queryset = Sprint.objects.select_related("project").all()
    serializer_class = SprintSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch", "delete"]

    def partial_update(self, request, *args, **kwargs):
        sprint = self.get_object()
        if not (is_admin_user(request.user) or sprint.project.owner == request.user):
            self.permission_denied(request, message="You do not have permission to update this sprint.")
        serializer = self.get_serializer(sprint, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        sprint = self.get_object()
        if not (is_admin_user(request.user) or sprint.project.owner == request.user):
            self.permission_denied(request, message="You do not have permission to delete this sprint.")
        sprint.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
