from __future__ import annotations

from rest_framework.permissions import BasePermission


def is_admin_user(user) -> bool:
    if not getattr(user, "is_authenticated", False):
        return False
    profile = getattr(user, "profile", None)
    return bool(getattr(user, "is_superuser", False) or getattr(profile, "role", "") == "admin")


class IsAdmin(BasePermission):
    def has_permission(self, request, view) -> bool:
        return is_admin_user(request.user)

    def has_object_permission(self, request, view, obj) -> bool:
        return is_admin_user(request.user)


class IsOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        return is_admin_user(request.user) or getattr(obj, "owner", None) == request.user


class IsAssignee(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        return is_admin_user(request.user) or getattr(obj, "assignee", None) == request.user

