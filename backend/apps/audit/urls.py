from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, ToolExecutionViewSet

router = DefaultRouter()
router.register(r'logs', AuditLogViewSet, basename='audit-logs')
router.register(r'tool-executions', ToolExecutionViewSet, basename='tool-executions')

urlpatterns = [
    path('', include(router.urls)),
]
