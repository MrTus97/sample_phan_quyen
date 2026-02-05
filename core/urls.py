from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import RoleViewSet, PolicyViewSet, RolePolicyViewSet, UserRoleViewSet, ListCreateUserView, DetailUserView

router = DefaultRouter()
router.register("roles", RoleViewSet, basename="role")
router.register("policies", PolicyViewSet, basename="policy")
router.register("role-policies", RolePolicyViewSet, basename="role-policy")
router.register("user-roles", UserRoleViewSet, basename="user-role")

urlpatterns = [
    path("", include(router.urls)),
    path("users/", ListCreateUserView.as_view(), name="user-list"),
    path("users/<int:user_id>/", DetailUserView.as_view(), name="user-detail"),
]
