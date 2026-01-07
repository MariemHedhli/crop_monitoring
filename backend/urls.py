
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from crop_monitoring.views import (
    SensorReadingViewSet,
    AnomalyEventViewSet,
    AgentRecommendationViewSet,
    dashboard,
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

router = DefaultRouter()
router.register('sensor-readings', SensorReadingViewSet)
router.register('anomalies', AnomalyEventViewSet)
router.register('recommendations', AgentRecommendationViewSet)

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
