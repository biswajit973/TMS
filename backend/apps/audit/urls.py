from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import ActivityLogViewSet, ProjectActivityView, TaskActivityView


router = DefaultRouter()
router.register("activity", ActivityLogViewSet, basename="activity")

urlpatterns = [
    path("tasks/<int:task_id>/activity/", TaskActivityView.as_view(), name="task-activity"),
    path("projects/<int:project_id>/activity/", ProjectActivityView.as_view(), name="project-activity"),
] + router.urls

