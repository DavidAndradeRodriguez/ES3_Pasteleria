from django import forms
from django.utils import timezone
from .models import Encargo

class EncargoForm(forms.ModelForm):
    class Meta:
        model = Encargo
        fields = ['nombre_cliente', 'correo', 'fecha_retiro', 'cantidad']
        widgets = {
            'nombre_cliente': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. María Pérez'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ejemplo@correo.com'}),
            'fecha_retiro': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 3, 'value': 1}),
        }

    # Recibe el producto desde la vista para poder revisar su stock
    def __init__(self, *args, **kwargs):
        self.producto = kwargs.pop('producto', None)
        super().__init__(*args, **kwargs)

    def clean_cantidad(self):
        cantidad = self.cleaned_data.get('cantidad')
        if cantidad is None or cantidad < 1 or cantidad > 3:
            raise forms.ValidationError("La cantidad debe ser entre 1 y 3 unidades por encargo.")
        
        # Validar que no supere el stock disponible del producto
        if self.producto and cantidad > self.producto.stock:
            raise forms.ValidationError(f"Stock insuficiente. Solo quedan {self.producto.stock} unidades disponibles.")
        
        return cantidad

    def clean_fecha_retiro(self):
        fecha_retiro = self.cleaned_data.get('fecha_retiro')
        hoy = timezone.localdate()
        if fecha_retiro and fecha_retiro < hoy:
            raise forms.ValidationError("La fecha de retiro no puede ser anterior a hoy.")
        return fecha_retiro