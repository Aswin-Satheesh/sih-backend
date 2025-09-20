# couns/permissions.py
from rest_framework import permissions
from core.models import Counselor # Import from core

class IsCounselor(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return hasattr(request.user, 'counselor')