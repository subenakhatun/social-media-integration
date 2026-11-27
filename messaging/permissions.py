
from rest_framework.permissions import BasePermission


def get_user_role(user):

    if not user or not user.is_authenticated:
        return None

    if user.is_superuser:
        return 'admin'

    try:
        return user.profile.role
    except Exception:
        return None


class IsAdmin(BasePermission):

    def has_permission(self, request, view):
        return get_user_role(request.user) == 'admin'


class IsAdminOrManager(BasePermission):

    def has_permission(self, request, view):
        return get_user_role(request.user) in [
            'admin',
            'manager'
        ]


class IsAuthenticatedStaff(BasePermission):

    def has_permission(self, request, view):
        return get_user_role(request.user) in [
            'admin',
            'manager',
            'staff'
        ]


class CanManageTeam(BasePermission):

    def has_permission(self, request, view):
        role = get_user_role(request.user)

        print("CAN MANAGE USER:", request.user.username)
        print("CAN MANAGE ROLE:", role)

        return role in [
            'admin',
            'manager'
        ]


class CanManageSettings(BasePermission):

    def has_permission(self, request, view):
        return get_user_role(request.user) == 'admin'
get_user_role