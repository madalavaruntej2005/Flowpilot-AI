from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import KnowledgeDocumentViewSet

router = DefaultRouter()
router.register(r'documents', KnowledgeDocumentViewSet, basename='knowledge-documents')

urlpatterns = [
    path('', include(router.urls)),
    path('search/', KnowledgeDocumentViewSet.as_view({'post': 'search'}), name='knowledge-search'),
]
