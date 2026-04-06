from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import CommentViewSet, TaskCommentListCreateView


router = DefaultRouter()
router.register("comments", CommentViewSet, basename="comment")

urlpatterns = [
    path("tasks/<int:task_id>/comments/", TaskCommentListCreateView.as_view(), name="task-comments"),
] + router.urls

