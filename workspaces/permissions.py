from rest_framework import permissions


class IsWorkspaceOwnerOrReadOnly(permissions.BasePermission):
    """
    Sirf workspace owner ko edit/delete (POST, PUT, PATCH, DELETE) karne do.
    Baaki members sirf read (GET, HEAD, OPTIONS) kar sakte hain.
    """

    def has_object_permission(self, request, view, obj):
        # SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS') -> Read-only sab members ke liye allowed
        if request.method in permissions.SAFE_METHODS:
            return True

        # Edit/Delete sirf owner ke liye allowed
        return obj.owner == request.user