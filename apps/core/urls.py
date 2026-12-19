from django.urls import path
from .views import HealthView, DashboardStatsView

urlpatterns = [
    path('health/', HealthView.as_view(), name='health'),
    path('dashboard/', DashboardStatsView.as_view(), name='dashboard-stats'),
]
