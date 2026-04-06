import django_filters

from .models import Task


class TaskFilter(django_filters.FilterSet):
    assignee_id = django_filters.NumberFilter(field_name="assignee_id")
    sprint_id = django_filters.NumberFilter(field_name="sprint_id")
    due_date_after = django_filters.DateFilter(field_name="due_date", lookup_expr="gte")
    due_date_before = django_filters.DateFilter(field_name="due_date", lookup_expr="lte")

    class Meta:
        model = Task
        fields = ["status", "priority", "assignee_id", "sprint_id", "due_date_after", "due_date_before"]
