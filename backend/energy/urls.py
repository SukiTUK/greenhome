from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"buildings", views.BuildingViewSet)
router.register(r"readings", views.EnergyReadingViewSet, basename="reading")
router.register(r"emission-factors", views.EmissionFactorViewSet)

urlpatterns = [
    path("", views.api_overview, name="api-overview"),
    path("", include(router.urls)),
]
