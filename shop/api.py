from rest_framework import mixins, permissions, viewsets
from rest_framework.exceptions import MethodNotAllowed
from .models import Linea, Producto, Encargo
from .serializers import (
    LineaSerializer,
    ProductoSerializer,
    ProductoStaffPatchSerializer,
    EncargoSerializer,
)


class LineaViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Linea.objects.all()
    serializer_class = LineaSerializer
    permission_classes = [permissions.AllowAny]


class ProductoViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [permissions.AllowAny]

    def get_permissions(self):
        if self.action in ['partial_update', 'update']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]

    def get_serializer_class(self):
        if self.action in ['partial_update', 'update']:
            return ProductoStaffPatchSerializer
        return ProductoSerializer

    def get_queryset(self):
        user = self.request.user
        # Staff autenticado con JWT puede ver y modificar incluso productos no disponibles
        if user and user.is_authenticated and user.is_staff:
            qs = Producto.objects.select_related('linea').all()
        else:
            qs = Producto.objects.select_related('linea').filter(disponible=True)

        linea_id = self.request.query_params.get('linea')
        buscar = self.request.query_params.get('buscar')

        if linea_id:
            qs = qs.filter(linea_id=linea_id)
        if buscar:
            qs = qs.filter(nombre__icontains=buscar)

        return qs

    def update(self, request, *args, **kwargs):
        # Solo permite PATCH; PUT responde 405
        if not kwargs.get('partial', False):
            raise MethodNotAllowed('PUT')
        return super().update(request, *args, **kwargs)


class EncargoViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = EncargoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Encargo.objects.filter(usuario=self.request.user).select_related('producto').order_by('-fecha_hora')

    def perform_create(self, serializer):
        encargo = serializer.save(
            usuario=self.request.user,
            nombre_cliente=self.request.user.get_full_name() or self.request.user.username,
            correo=self.request.user.email,
        )
        producto = encargo.producto
        producto.stock -= encargo.cantidad
        producto.save()