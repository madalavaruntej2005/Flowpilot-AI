from rest_framework import permissions

class IsOrgAdmin(permissions.BasePermission):
    """
    Allows access only to users who have an ADMIN role in the targeted organization.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        org_id = request.headers.get('X-Organization-ID') or request.query_params.get('organization_id')
        if not org_id:
            return True # Fallback to object-level or view-level check
        return request.user.memberships.filter(organization_id=org_id, role__name='ADMIN').exists()


class IsOrgManager(permissions.BasePermission):
    """
    Allows access to users who have ADMIN or MANAGER role in the targeted organization.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        org_id = request.headers.get('X-Organization-ID') or request.query_params.get('organization_id')
        if not org_id:
            return True
        return request.user.memberships.filter(
            organization_id=org_id, 
            role__name__in=['ADMIN', 'MANAGER']
        ).exists()
