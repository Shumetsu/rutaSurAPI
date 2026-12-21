from rest_framework.permissions import BasePermission, SAFE_METHODS

# Roles = grupos de Django: Administrador, Tecnico, Cliente


def tiene_grupo(user, *grupos):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name__in=grupos).exists()
    )


class AdminEscrituraLecturaResto(BasePermission):
    """Administrador: todo. Técnico y Cliente: solo lectura."""
    message = 'Su rol solo permite consultar este recurso.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return tiene_grupo(request.user, 'Administrador', 'Tecnico', 'Cliente')
        return tiene_grupo(request.user, 'Administrador')


class OrdenesPermiso(BasePermission):
    """Administrador y Técnico: CRUD de órdenes (DELETE solo Administrador). Cliente: solo lectura."""
    message = 'Su rol no tiene permiso para esta operación sobre órdenes.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return tiene_grupo(request.user, 'Administrador', 'Tecnico', 'Cliente')
        if request.method == 'DELETE':
            return tiene_grupo(request.user, 'Administrador')
        return tiene_grupo(request.user, 'Administrador', 'Tecnico')
