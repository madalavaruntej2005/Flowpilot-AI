from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('apps.accounts.urls')),
    path('api/v1/organizations/', include('apps.organizations.urls')),
    path('api/v1/agents/', include('apps.agents.urls')),
    path('api/v1/workflows/', include('apps.workflows.urls_workflows')),
    path('api/v1/workflow-runs/', include('apps.workflows.urls_runs')),
    path('api/v1/approvals/', include('apps.approvals.urls')),
    path('api/v1/integrations/', include('apps.integrations.urls')),
    path('api/v1/tasks/', include('apps.tasks.urls')),
    path('api/v1/knowledge/', include('apps.knowledge.urls')),
    path('api/v1/analytics/', include('apps.analytics.urls')),
    path('api/v1/audit/', include('apps.audit.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
]
