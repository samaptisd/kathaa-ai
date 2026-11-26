from rest_framework.permissions import BasePermission


class RolePermission(BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.is_staff or user.role in self.allowed_roles))


class IsStudent(RolePermission):
    allowed_roles = ("student",)


class IsTutor(RolePermission):
    allowed_roles = ("tutor",)


class IsSponsor(RolePermission):
    allowed_roles = ("sponsor",)


class IsAdmin(RolePermission):
    allowed_roles = ("admin",)


class IsOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        owner = getattr(obj, "user", None) or getattr(obj, "owner", None)
        return owner == request.user or request.user.is_staff
