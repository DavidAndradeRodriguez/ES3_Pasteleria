from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Encargo


class RegistroUsuarioForm(UserCreationForm):
    first_name = forms.CharField(
        label="Nombre",
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Ana Pérez'})
    )
    email = forms.EmailField(
        label="Correo electrónico",
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ejemplo@correo.cl'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Este correo electrónico ya está registrado en otra cuenta.")
        return email


class EncargoForm(forms.ModelForm):
    class Meta:
        model = Encargo
        fields = ['fecha_retiro', 'cantidad']
        widgets = {
            'fecha_retiro': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 3, 'value': 1}),
        }

    def __init__(self, *args, **kwargs):
        self.producto = kwargs.pop('producto', None)
        super().__init__(*args, **kwargs)

    def clean_cantidad(self):
        cantidad = self.cleaned_data.get('cantidad')
        if cantidad is None or cantidad < 1 or cantidad > 3:
            raise forms.ValidationError("La cantidad debe ser entre 1 y 3 unidades por encargo.")

        if self.producto:
            if not self.producto.disponible or self.producto.stock <= 0:
                raise forms.ValidationError("Este producto se encuentra agotado o no disponible.")
            if cantidad > self.producto.stock:
                raise forms.ValidationError(
                    f"Stock insuficiente. Solo quedan {self.producto.stock} unidades disponibles."
                )
        return cantidad

    def clean_fecha_retiro(self):
        fecha_retiro = self.cleaned_data.get('fecha_retiro')
        hoy = timezone.localdate()
        if fecha_retiro and fecha_retiro < hoy:
            raise forms.ValidationError("La fecha de retiro no puede ser anterior a hoy.")
        return fecha_retiro