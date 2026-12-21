from django.urls import path

from . import views

urlpatterns = [
    path('clientes/', views.ClienteListaView.as_view(), name='clientes'),
    path('clientes/<int:pk>/', views.ClienteDetalleView.as_view(), name='cliente-detalle'),
    path('categorias/', views.CategoriaListaView.as_view(), name='categorias'),
    path('categorias/<int:pk>/', views.CategoriaDetalleView.as_view(), name='categoria-detalle'),
    path('vehiculos/', views.VehiculoListaView.as_view(), name='vehiculos'),
    path('vehiculos/<int:pk>/', views.VehiculoDetalleView.as_view(), name='vehiculo-detalle'),
    path('ordenes/', views.OrdenListaView.as_view(), name='ordenes'),
    path('ordenes/<int:pk>/', views.OrdenDetalleView.as_view(), name='orden-detalle'),
]