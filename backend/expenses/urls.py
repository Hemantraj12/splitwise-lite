from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from expenses.views import GroupViewSet, RegisterView

router = DefaultRouter()
router.register("groups", GroupViewSet, basename="group")

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", obtain_auth_token, name="login"),
    path("", include(router.urls)),
]
