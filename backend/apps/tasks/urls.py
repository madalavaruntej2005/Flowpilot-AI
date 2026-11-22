from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BusinessTaskViewSet

router = DefaultRouter()
router.register(r'', BusinessTaskViewSet, basename='business-tasks')

urlpatterns = [
    path('', include(router.urls)),
]
