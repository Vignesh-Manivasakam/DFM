from rest_framework.routers import DefaultRouter

from teams.views import DriveViewSet

router = DefaultRouter()
router.register("drives", DriveViewSet, basename="drive")

urlpatterns = router.urls
