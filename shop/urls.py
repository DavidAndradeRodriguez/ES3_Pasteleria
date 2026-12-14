from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogo_view, name='catalogo'),
    path('producto/<int:pk>/', views.detalle_producto_view, name='detalle_producto'),
    path('mis-encargos/', views.mis_encargos_view, name='mis_encargos'),
    path('comprobante/<uuid:codigo>/', views.comprobante_encargo_view, name='comprobante_encargo'),
    path('registro/', views.registro_view, name='registro'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
]