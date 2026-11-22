from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WorkflowRunViewSet

router = DefaultRouter()
router.register(r'', WorkflowRunViewSet, basename='workflow-runs')

urlpatterns = [
    path('', include(router.urls)),
]
