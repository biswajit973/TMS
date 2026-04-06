from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    BoardView,
    LabelViewSet,
    ProjectLabelListCreateView,
    ProjectSprintListCreateView,
    ProjectTaskListCreateView,
    SprintViewSet,
    TaskViewSet,
)


router = DefaultRouter()
router.register("tasks", TaskViewSet, basename="task")
router.register("labels", LabelViewSet, basename="label")
router.register("sprints", SprintViewSet, basename="sprint")

urlpatterns = [
    path("projects/<int:project_id>/tasks/", ProjectTaskListCreateView.as_view(), name="project-tasks"),
    path("projects/<int:project_id>/board/", BoardView.as_view(), name="project-board"),
    path("projects/<int:project_id>/labels/", ProjectLabelListCreateView.as_view(), name="project-labels"),
    path("projects/<int:project_id>/sprints/", ProjectSprintListCreateView.as_view(), name="project-sprints"),
] + router.urls
