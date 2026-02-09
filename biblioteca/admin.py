# ========================================
# ARCHIVO: libros/admin.py
# Configuración del panel de administración para libros
# ========================================

from django.contrib import admin
from .models import Libro

@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    """
    Configuración avanzada del admin para el modelo Libro.
    Proporciona una interfaz rica para gestionar libros.
    """
    
    # Campos a mostrar en la lista
    list_display = [
        'titulo', 
        'autor', 
        'isbn', 
        'precio_formateado', 
        'stock', 
        'disponible',
        'fecha_publicacion',
        'activo',
        'precio'
    ]
    
    # Campos por los que se puede filtrar
    list_filter = [
        'activo',
        'fecha_publicacion', 
        'fecha_creacion',
        #('precio', admin.RangeNumericFilter),  # Filtro por rango de precio
        #('stock', admin.RangeNumericFilter),   # Filtro por rango de stock
    ]
    
    # Campos de búsqueda
    search_fields = [
        'titulo', 
        'autor', 
        'isbn',
        'descripcion'
    ]
    
    # Campos editables directamente en la lista
    list_editable = [
        'precio', 
        'stock', 
        'activo'
    ]
    
    # Ordenamiento por defecto
    ordering = ['-fecha_creacion']
    
    # Campos de solo lectura
    readonly_fields = [
        'fecha_creacion', 
        'fecha_actualizacion'
    ]
    
    # Organización de campos en el formulario
    fieldsets = [
        ('Información Básica', {
            'fields': ('titulo', 'autor', 'isbn')
        }),
        ('Detalles de Publicación', {
            'fields': ('fecha_publicacion', 'descripcion')
        }),
        ('Inventario y Precio', {
            'fields': ('precio', 'stock', 'activo'),
            'classes': ['collapse']  # Sección colapsable
        }),
        ('Auditoría', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ['collapse']
        })
    ]
    
    # Filtro de fecha con jerarquía
    date_hierarchy = 'fecha_creacion'
    
    # Paginación
    list_per_page = 25
    list_max_show_all = 100
    
    # Acciones personalizadas
    actions = ['marcar_como_agotado', 'marcar_como_disponible', 'duplicar_libros']
    
    def marcar_como_agotado(self, request, queryset):
        """Acción personalizada: marcar libros como agotados"""
        updated = queryset.update(stock=0)
        self.message_user(
            request, 
            f'{updated} libros marcados como agotados.'
        )
    marcar_como_agotado.short_description = "Marcar como agotado (stock = 0)"
    
    def marcar_como_disponible(self, request, queryset):
        """Acción personalizada: activar libros"""
        updated = queryset.update(activo=True)
        self.message_user(
            request, 
            f'{updated} libros marcados como disponibles.'
        )
    marcar_como_disponible.short_description = "Marcar como disponibles"
    
    def duplicar_libros(self, request, queryset):
        """Acción personalizada: crear copias de libros seleccionados"""
        duplicados = 0
        for libro in queryset:
            # Crear copia con ISBN modificado
            nuevo_isbn = f"{libro.isbn}-COPY"
            Libro.objects.create(
                titulo=f"{libro.titulo} (Copia)",
                autor=libro.autor,
                isbn=nuevo_isbn,
                fecha_publicacion=libro.fecha_publicacion,
                precio=libro.precio,
                stock=libro.stock,
                descripcion=libro.descripcion,
                activo=libro.activo
            )
            duplicados += 1
        
        self.message_user(
            request, 
            f'{duplicados} libros duplicados exitosamente.'
        )
    duplicar_libros.short_description = "Crear copias de libros seleccionados"
    
    def get_queryset(self, request):
        """Optimizar consultas con select_related si fuera necesario"""
        return super().get_queryset(request)
    
    def save_model(self, request, obj, form, change):
        """Personalizar el guardado desde el admin"""
        super().save_model(request, obj, form, change)
        
        # Aquí se podría agregar lógica para sincronizar con MongoDB
        # Por ejemplo:
        # sync_libro_to_mongodb(obj)


# Personalización del título del admin
admin.site.site_header = "Sistema de Biblioteca UTH"
admin.site.site_title = "Biblioteca UTH Admin"
admin.site.index_title = "Panel de Administración"