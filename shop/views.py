from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from .models import Producto, Linea, Encargo
from .forms import EncargoForm, RegistroUsuarioForm


def catalogo_view(request):
    productos = Producto.objects.filter(disponible=True)
    lineas = Linea.objects.all()

    q = request.GET.get('q')
    linea_id = request.GET.get('linea')

    if q:
        productos = productos.filter(nombre__icontains=q)
    if linea_id:
        productos = productos.filter(linea_id=linea_id)

    context = {
        'productos': productos,
        'lineas': lineas,
        'q': q,
        'linea_seleccionada': linea_id,
    }
    return render(request, 'shop/catalogo.html', context)


def detalle_producto_view(request, pk):
    producto = get_object_or_404(Producto, pk=pk, disponible=True)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            login_url = reverse('login')
            next_url = reverse('detalle_producto', kwargs={'pk': producto.pk})
            return redirect(f"{login_url}?next={next_url}")

        form = EncargoForm(request.POST, producto=producto)
        if form.is_valid():
            encargo = form.save(commit=False)
            encargo.producto = producto
            encargo.usuario = request.user
            encargo.nombre_cliente = request.user.get_full_name() or request.user.username
            encargo.correo = request.user.email
            encargo.save()

            producto.stock -= encargo.cantidad
            producto.save()

            return redirect('comprobante_encargo', codigo=encargo.codigo)
    else:
        form = EncargoForm(producto=producto)

    return render(request, 'shop/detalle.html', {'producto': producto, 'form': form})


@login_required
def mis_encargos_view(request):
    encargos = Encargo.objects.filter(usuario=request.user).select_related('producto').order_by('-fecha_hora')
    return render(request, 'shop/mis_encargos.html', {'encargos': encargos})


@login_required
def comprobante_encargo_view(request, codigo):
    # Filtra por usuario: si el comprobante pertenece a otra cuenta responde 404
    encargo = get_object_or_404(Encargo, codigo=codigo, usuario=request.user)
    total = encargo.producto.precio * encargo.cantidad
    return render(request, 'shop/comprobante.html', {'encargo': encargo, 'total': total})


def registro_view(request):
    if request.user.is_authenticated:
        return redirect('catalogo')

    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, f"¡Bienvenido/a {usuario.first_name or usuario.username}!")
            next_url = request.GET.get('next') or request.POST.get('next')
            return redirect(next_url or 'catalogo')
    else:
        form = RegistroUsuarioForm()

    return render(request, 'shop/registro.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'shop/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = 'catalogo'