from django.shortcuts import render
from .models import Producto, Linea

def catalogo_view(request):
    # Obtener productos disponibles inicialmente y todas las líneas
    productos = Producto.objects.filter(disponible=True)
    lineas = Linea.objects.all()

    # Capturar parámetros de la URL 
    q = request.GET.get('q')
    linea_id = request.GET.get('linea')

    # Filtrar por nombre si se envió el parámetro 
    if q:
        productos = productos.filter(nombre__icontains=q)
    
    # Filtrar por línea si se seleccionó una categoría
    if linea_id:
        productos = productos.filter(linea_id=linea_id)

    # Contexto con los datos para la plantilla
    context = {
        'productos': productos,
        'lineas': lineas,
        'q': q,
        'linea_seleccionada': linea_id,
    }
    
    return render(request, 'shop/catalogo.html', context)









from django.shortcuts import render, get_object_or_404, redirect
from .models import Producto, Encargo
from .forms import EncargoForm

def detalle_producto_view(request, pk):
    producto = get_object_or_404(Producto, pk=pk, disponible=True)

    if request.method == 'POST':
        form = EncargoForm(request.POST, producto=producto)
        if form.is_valid():
            encargo = form.save(commit=False)
            encargo.producto = producto
            encargo.save()

            # Descontar stock
            producto.stock -= encargo.cantidad
            producto.save()

            # Redirigir (PRG) al comprobante para evitar duplicidad al recargar (F5)
            return redirect('comprobante_encargo', codigo=encargo.codigo)
    else:
        form = EncargoForm(producto=producto)

    context = {
        'producto': producto,
        'form': form,
    }
    return render(request, 'shop/detalle.html', context)

def comprobante_encargo_view(request, codigo):
    # Busca el encargo por su código UUID único
    encargo = get_object_or_404(Encargo, codigo=codigo)
    total = encargo.producto.precio * encargo.cantidad

    context = {
        'encargo': encargo,
        'total': total,
    }
    return render(request, 'shop/comprobante.html', context)

