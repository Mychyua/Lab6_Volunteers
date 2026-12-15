from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.utils import extend_schema
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from movement import views


@extend_schema(tags=["Вход"], summary="Получить токены по логину и паролю")
class LoginView(TokenObtainPairView):
    pass


@extend_schema(tags=["Вход"], summary="Обновить токен доступа")
class RefreshView(TokenRefreshView):
    pass


router = SimpleRouter()
router.register("volunteers", views.VolunteerViewSet)
router.register("events", views.EventViewSet)
router.register("signups", views.SignupViewSet)
router.register("announcements", views.AnnouncementViewSet)

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="swagger")),
    path("swagger/", SpectacularSwaggerView.as_view(
        url_name="schema", template_name="swagger.html",
    ), name="swagger"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/token/", LoginView.as_view()),
    path("api/token/refresh/", RefreshView.as_view()),
    path("api/", include(router.urls)),
]
