from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
from .permissions import AdminEscrituraLecturaResto, OrdenesPermiso
from .serializers import ClienteSerializer, CategoriaServicioSerializer, VehiculoSerializer, OrdenTrabajoSerializer



class BaseListaView(APIView):
    """GET (listar) y POST (crear) para cualquier modelo."""
    modelo = None
    serializer_class = None

    def get_queryset(self, request):
        return self.modelo.objects.all().order_by('id')

    def get(self, request):
        serializer = self.serializer_class(self.get_queryset(request), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)  # 400 automático con detalle en JSON
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class BaseDetalleView(APIView):
    """GET, PUT, PATCH y DELETE de un registro por id."""
    modelo = None
    serializer_class = None

    def get_objeto(self, pk):
        return get_object_or_404(self.modelo, pk=pk)  # 404 si no existe

    def get(self, request, pk):
        serializer = self.serializer_class(self.get_objeto(pk))
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        serializer = self.serializer_class(self.get_objeto(pk), data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        serializer = self.serializer_class(
            self.get_objeto(pk), data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        objeto = self.get_objeto(pk)
        try:
            objeto.delete()
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar: el registro tiene datos relacionados protegidos.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


# ---------- Clientes ----------
class ClienteListaView(BaseListaView):
    modelo = Cliente
    serializer_class = ClienteSerializer
    permission_classes = [AdminEscrituraLecturaResto]


class ClienteDetalleView(BaseDetalleView):
    modelo = Cliente
    serializer_class = ClienteSerializer
    permission_classes = [AdminEscrituraLecturaResto]


# ---------- Categorías ----------
class CategoriaListaView(BaseListaView):
    modelo = CategoriaServicio
    serializer_class = CategoriaServicioSerializer
    permission_classes = [AdminEscrituraLecturaResto]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        activa = request.query_params.get('activa')  # /api/categorias/?activa=true
        if activa is not None:
            qs = qs.filter(activa=activa.lower() in ('true', '1', 'si', 'sí'))
        return qs


class CategoriaDetalleView(BaseDetalleView):
    modelo = CategoriaServicio
    serializer_class = CategoriaServicioSerializer
    permission_classes = [AdminEscrituraLecturaResto]


# ---------- Vehículos ----------
class VehiculoListaView(BaseListaView):
    modelo = Vehiculo
    serializer_class = VehiculoSerializer
    permission_classes = [AdminEscrituraLecturaResto]

    def get_queryset(self, request):
        return Vehiculo.objects.select_related('propietario').order_by('id')


class VehiculoDetalleView(BaseDetalleView):
    modelo = Vehiculo
    serializer_class = VehiculoSerializer
    permission_classes = [AdminEscrituraLecturaResto]


# ---------- Órdenes de trabajo ----------
class OrdenListaView(BaseListaView):
    modelo = OrdenTrabajo
    serializer_class = OrdenTrabajoSerializer
    permission_classes = [OrdenesPermiso]

    def get_queryset(self, request):
        return OrdenTrabajo.objects.select_related('vehiculo', 'categoria').order_by('id')


class OrdenDetalleView(BaseDetalleView):
    modelo = OrdenTrabajo
    serializer_class = OrdenTrabajoSerializer
    permission_classes = [OrdenesPermiso]
