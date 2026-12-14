from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import CompletionViewSet, HabitViewSet, LogoutView, RegisterView, UserView, dashboard

router = DefaultRouter()
router.register("habits", HabitViewSet, basename="habit")
router.register("completions", CompletionViewSet, basename="completion")

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/me/", UserView.as_view(), name="user"),
    path("dashboard/", dashboard, name="dashboard"),
    path("", include(router.urls)),
]
