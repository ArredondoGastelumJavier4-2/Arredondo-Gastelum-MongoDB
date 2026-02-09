# ========================================
# ARCHIVO: biblioteca/urls.py
# Configuración de rutas URL
# ========================================

from django.urls import path
from . import views

urlpatterns = [
    # Página principal
    path('', views.inicio, name='inicio'),
    
    # CRUD de libros
    path('lista/', views.lista_libros, name='lista_libros'),
    path('detalle//', views.detalle_libro, name='detalle_libro'),
    path('crear/', views.crear_libro, name='crear_libro'),
    path('editar//', views.editar_libro, name='editar_libro'),
    path('eliminar//', views.eliminar_libro, name='eliminar_libro'),
    
    # Dashboard
    path('estadisticas/', views.estadisticas, name='estadisticas'),
    path('listar/', views.listar_libros, name='listar_libros'),  # ✅ ESTA
]