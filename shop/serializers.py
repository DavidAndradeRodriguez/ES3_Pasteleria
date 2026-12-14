from django.utils import timezone
from rest_framework import serializers
from .models import Linea, Producto, Encargo


class LineaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Linea
        fields = ['id', 'nombre']


class ProductoSerializer(serializers.ModelSerializer):
    linea = serializers.ReadOnlyField(source='linea.nombre')
    linea_id = serializers.ReadOnlyField(source='linea.id')
    agotado = serializers.ReadOnlyField()

    class Meta:
        model = Producto
        fields = [
            'id', 'linea_id', 'linea', 'nombre', 'fotografia',
            'precio', 'porciones', 'apto_celiacos', 'stock',
            'disponible', 'agotado'
        ]


class ProductoStaffPatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        fields = ['id', 'nombre', 'precio', 'stock', 'disponible']
        read_only_fields = ['id', 'nombre']

    def validate_precio(self, value):
        if value < 0:
            raise serializers.ValidationError("El precio no puede ser negativo.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("El stock no puede ser negativo.")
        return value


class EncargoSerializer(serializers.ModelSerializer):
    usuario = serializers.ReadOnlyField(source='usuario.username')
    producto_nombre = serializers.ReadOnlyField(source='producto.nombre')
    total = serializers.ReadOnlyField()
    producto = serializers.PrimaryKeyRelatedField(
        queryset=Producto.objects.filter(disponible=True)
    )

    class Meta:
        model = Encargo
        fields = [
            'id', 'codigo', 'usuario', 'producto', 'producto_nombre',
            'cantidad', 'fecha_retiro', 'fecha_hora', 'total'
        ]
        read_only_fields = ['id', 'codigo', 'usuario', 'fecha_hora', 'total']

    def validate_cantidad(self, value):
        if value < 1 or value > 3:
            raise serializers.ValidationError("La cantidad debe ser entre 1 y 3 unidades.")
        return value

    def validate_fecha_retiro(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("La fecha de retiro no puede ser anterior al día de hoy.")
        return value

    def validate(self, attrs):
        producto = attrs.get('producto')
        cantidad = attrs.get('cantidad', 1)

        if not producto.disponible or producto.stock <= 0:
            raise serializers.ValidationError("El producto está agotado o no disponible.")
        if cantidad > producto.stock:
            raise serializers.ValidationError(
                f"Stock insuficiente. Solo quedan {producto.stock} unidades disponibles."
            )
        return attrs