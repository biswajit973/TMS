from django.contrib import admin
from django.urls import include, path

from core.dashboard import DashboardStatsView


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.projects.urls")),
    path("api/v1/", include("apps.tasks.urls")),
    path("api/v1/", include("apps.comments.urls")),
    path("api/v1/", include("apps.audit.urls")),
    path("api/v1/dashboard/stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
]

