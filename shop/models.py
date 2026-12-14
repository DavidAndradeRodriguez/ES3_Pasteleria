import uuid
from django.conf import settings
from django.db import models


class Linea(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    linea = models.ForeignKey(Linea, on_delete=models.CASCADE, related_name='productos')
    nombre = models.CharField(max_length=150)
    fotografia = models.ImageField(upload_to='productos/')
    precio = models.IntegerField()
    porciones = models.IntegerField()
    apto_celiacos = models.BooleanField(default=False)
    stock = models.IntegerField()
    disponible = models.BooleanField(default=True)

    @property
    def agotado(self):
        return self.stock <= 0

    def __str__(self):
        return f"{self.nombre} (${self.precio})"


class Encargo(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='encargos',
    )
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='encargos')
    nombre_cliente = models.CharField(max_length=120, blank=True)
    correo = models.EmailField(blank=True)
    fecha_retiro = models.DateField()
    cantidad = models.IntegerField()
    fecha_hora = models.DateTimeField(auto_now_add=True)
    codigo = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    @property
    def total(self):
        return self.producto.precio * self.cantidad

    def save(self, *args, **kwargs):
        if self.usuario_id:
            if not self.nombre_cliente:
                self.nombre_cliente = self.usuario.get_full_name() or self.usuario.username
            if not self.correo:
                self.correo = self.usuario.email
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Encargo {self.codigo} - {self.usuario.username}"