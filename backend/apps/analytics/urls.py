from django.urls import path
from .views import AnalyticsOverviewView, AnalyticsWorkflowsView, AnalyticsAgentsView, AnalyticsUsageView

urlpatterns = [
    path('overview/', AnalyticsOverviewView.as_view(), name='analytics-overview'),
    path('workflows/', AnalyticsWorkflowsView.as_view(), name='analytics-workflows'),
    path('agents/', AnalyticsAgentsView.as_view(), name='analytics-agents'),
    path('usage/', AnalyticsUsageView.as_view(), name='analytics-usage'),
    path('costs/', AnalyticsUsageView.as_view(), name='analytics-costs'),
]
