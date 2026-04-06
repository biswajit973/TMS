from decimal import Decimal

from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import ActivityLog
from apps.audit.serializers import ActivityLogSerializer
from apps.accounts.serializers import UserSummarySerializer
from apps.tasks.serializers import TaskListSerializer
from apps.tasks.models import Task


class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        top_level_tasks = Task.objects.filter(parent_task__isnull=True)
        assigned_items = list(
            Task.objects.select_related("assignee", "assignee__profile", "sprint")
            .prefetch_related("labels")
            .filter(assignee__isnull=False)
        )
        my_tasks = (
            Task.objects.select_related("assignee", "assignee__profile", "reporter", "reporter__profile", "sprint", "parent_task")
            .prefetch_related("labels")
            .filter(assignee=request.user)
            .order_by("due_date", "-updated_at")[:5]
        )
        recent_activity = ActivityLog.objects.select_related("user", "task", "project").order_by("-created_at")[:10]

        by_status = {
            "open": top_level_tasks.filter(status=Task.Status.OPEN).count(),
            "in_progress": top_level_tasks.filter(status=Task.Status.IN_PROGRESS).count(),
            "blocked": top_level_tasks.filter(status=Task.Status.BLOCKED).count(),
            "resolved": top_level_tasks.filter(status=Task.Status.RESOLVED).count(),
        }

        allocations = []
        assignees = {
            item.assignee_id: item.assignee
            for item in assigned_items
            if item.assignee_id is not None
        }
        for assignee_id, assignee in assignees.items():
            user_items = [item for item in assigned_items if item.assignee_id == assignee_id]
            estimated = sum((item.estimated_hours for item in user_items), Decimal("0"))
            logged = sum((item.logged_hours for item in user_items), Decimal("0"))
            remaining = sum((item.remaining_hours for item in user_items), Decimal("0"))
            allocations.append(
                {
                    "user": UserSummarySerializer(assignee).data,
                    "estimated_hours": float(estimated),
                    "logged_hours": float(logged),
                    "remaining_hours": float(remaining),
                    "tasks": [
                        {
                            "id": item.id,
                            "title": item.title,
                            "status": item.status,
                            "sprint_name": item.sprint.name if item.sprint else None,
                        }
                        for item in sorted(user_items, key=lambda item: (item.status, item.title))[:4]
                    ],
                }
            )
        allocations.sort(key=lambda item: (-item["remaining_hours"], item["user"]["username"]))

        payload = {
            "total_tasks": top_level_tasks.count(),
            "by_status": by_status,
            "overdue_count": top_level_tasks.filter(due_date__lt=timezone.localdate()).exclude(status=Task.Status.RESOLVED).count(),
            "my_tasks_count": Task.objects.filter(assignee=request.user).count(),
            "my_tasks": TaskListSerializer(my_tasks, many=True).data,
            "team_time_allocation": allocations,
            "recent_activity": ActivityLogSerializer(recent_activity, many=True).data,
        }
        return Response(payload)
