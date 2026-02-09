# ========================================
# ARCHIVO: libros/views.py
# Sistema Híbrido: MySQL (Django ORM) + MongoDB (PyMongo)
# ========================================

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum
from datetime import datetime

from .models import Libro
from .mongo_utils import get_mongo_db


# ==========================================
# VISTA: Página de Inicio
# ==========================================
def inicio(request):
    """
    Vista principal del sistema.
    Muestra estadísticas generales combinando datos de MySQL y MongoDB.
    """
    total_libros_mysql = Libro.objects.count()

    db_catalogo = get_mongo_db("catalogo")
    db_logs = get_mongo_db("logs")
    db_stats = get_mongo_db("estadisticas")

    total_libros_mongo = (
        db_catalogo["libros"].count_documents({})
        if db_catalogo is not None
        else 0
    )

    # OJO: colección de stats (ajusta si tu colección tiene otro nombre)
    top_libros = []
    if db_stats is not None:
        # si tu colección real se llama diferente, cambia "estadisticas"
        top_libros = list(
            db_stats["estadisticas"].find().sort("views", -1).limit(5)
        )

    if db_logs is not None:
        db_logs["logs"].insert_one({
            "pagina": "inicio",
            "timestamp": datetime.now(),
            "ip": request.META.get("REMOTE_ADDR", "unknown")
        })

    context = {
        "total_libros_mysql": total_libros_mysql,
        "total_libros_mongo": total_libros_mongo,
        "top_libros": top_libros
    }

    return render(request, "libros/inicio.html", context)


# ==========================================
# VISTA: Listar libros desde Mongo (CATALOGO)
# ==========================================
def listar_libros(request):
    """
    Lista todos los libros desde MongoDB Atlas (DB: catalogo / colección: libros)
    """
    db_catalogo = get_mongo_db("catalogo")

    if db_catalogo is None:
        messages.error(request, "MongoDB no está habilitado o no hay conexión.")
        return render(
            request,
            "libros/listar_libros.html",
            {"libros": [], "query": "", "total_libros": 0}
        )

    col = db_catalogo["libros"]
    query = request.GET.get("q", "").strip()

    if query:
        libros_cursor = col.find({
            "$or": [
                {"titulo": {"$regex": query, "$options": "i"}},
                {"autor": {"$regex": query, "$options": "i"}},
            ]
        })
    else:
        libros_cursor = col.find()

    libros_list = list(libros_cursor)

    # para que templates no sufran con ObjectId
    for l in libros_list:
        if "_id" in l:
            l["_id"] = str(l["_id"])

    context = {
        "libros": libros_list,
        "query": query,
        "total_libros": len(libros_list),
    }

    return render(request, "libros/listar_libros.html", context)


# ==========================================
# VISTA: Lista de Libros (MySQL + stats Mongo)
# ==========================================
def lista_libros(request):
    """
    Catálogo completo desde MySQL + estadísticas desde Mongo.
    """
    libros = Libro.objects.all().order_by("-fecha_publicacion")

    db_stats = get_mongo_db("estadisticas")
    db_logs = get_mongo_db("logs")

    libros_con_stats = []
    for libro in libros:
        stats = None
        if db_stats is not None:
            stats = db_stats["estadisticas"].find_one({"libro_id": str(libro.id)})

        libros_con_stats.append({
            "libro": libro,
            "views": stats["views"] if stats else 0,
            "prestamos": stats.get("prestamos", 0) if stats else 0,
            "calificacion": stats.get("calificacion_promedio", 0.0) if stats else 0.0,
        })

    if db_logs is not None:
        db_logs["logs"].insert_one({
            "accion": "lista_libros",
            "timestamp": datetime.now(),
            "total_mostrados": len(libros_con_stats),
        })

    return render(request, "libros/lista_libros.html", {"libros_con_stats": libros_con_stats})


# ==========================================
# VISTA: Detalle de un Libro (MySQL + stats)
# ==========================================
def detalle_libro(request, libro_id):
    libro = get_object_or_404(Libro, id=libro_id)

    db_stats = get_mongo_db("estadisticas")
    db_logs = get_mongo_db("logs")

    views = 0
    prestamos = 0

    if db_stats is not None:
        stats = db_stats["estadisticas"].find_one({"libro_id": str(libro_id)})

        if stats:
            db_stats["estadisticas"].update_one(
                {"libro_id": str(libro_id)},
                {"$inc": {"views": 1}}
            )
            views = stats.get("views", 0) + 1
            prestamos = stats.get("prestamos", 0)
        else:
            db_stats["estadisticas"].insert_one({
                "libro_id": str(libro_id),
                "titulo": libro.titulo,
                "views": 1,
                "prestamos": 0,
                "calificacion_promedio": 0.0,
                "created_at": datetime.now(),
            })
            views = 1
            prestamos = 0

    if db_logs is not None:
        db_logs["logs"].insert_one({
            "accion": "ver_detalle",
            "libro_id": str(libro_id),
            "libro_titulo": libro.titulo,
            "timestamp": datetime.now(),
            "ip": request.META.get("REMOTE_ADDR", "unknown"),
        })

    context = {"libro": libro, "views": views, "prestamos": prestamos}
    return render(request, "libros/detalle_libro.html", context)


# ==========================================
# VISTA: Crear Libro (MySQL + Mongo catalogo + stats)
# ==========================================
def crear_libro(request):
    if request.method == "POST":
        titulo = request.POST.get("titulo")
        autor = request.POST.get("autor")
        isbn = request.POST.get("isbn")

        # 👇 viene del template
        anio_publicacion = request.POST.get("anio_publicacion")

        # extras del template (por si los quieres guardar en Mongo)
        categoria = request.POST.get("categoria")
        descripcion = request.POST.get("descripcion", "")
        disponible = request.POST.get("disponible", "true") == "true"
        copias_disponibles = int(request.POST.get("copias_disponibles", 1))
        calificacion = float(request.POST.get("calificacion", 0))

        # ✅ Convertimos año a una FECHA válida para MySQL (YYYY-01-01)
        try:
            anio_publicacion_int = int(anio_publicacion)
            fecha_publicacion = date(anio_publicacion_int, 1, 1)
        except (TypeError, ValueError):
            messages.error(request, "Año de publicación inválido.")
            return render(request, "libros/crear_libro.html")

        try:
            # ✅ OJO: en tu modelo Libro tienes campos como precio/stock?
            # Aquí guardamos lo mínimo seguro (ajusta si tu modelo pide más).
            libro = Libro.objects.create(
                titulo=titulo,
                autor=autor,
                isbn=isbn,
                fecha_publicacion=fecha_publicacion,
            )

            db_catalogo = get_mongo_db("catalogo")
            db_stats = get_mongo_db("estadisticas")
            db_logs = get_mongo_db("logs")

            if db_catalogo is not None:
                db_catalogo["libros"].insert_one({
                    "libro_id": int(libro.id),
                    "titulo": titulo,
                    "autor": autor,
                    "isbn": isbn,
                    "anio_publicacion": anio_publicacion_int,
                    "categoria": categoria,
                    "descripcion": descripcion,
                    "disponible": disponible,
                    "copias_disponibles": copias_disponibles,
                    "calificacion": calificacion,
                    "fecha_creacion": datetime.now(),
                })

            if db_stats is not None:
                db_stats["estadisticas"].insert_one({
                    "libro_id": str(libro.id),
                    "titulo": titulo,
                    "views": 0,
                    "prestamos": 0,
                    "calificacion_promedio": calificacion,
                    "created_at": datetime.now(),
                })

            if db_logs is not None:
                db_logs["logs"].insert_one({
                    "accion": "crear_libro",
                    "libro_id": str(libro.id),
                    "libro_titulo": titulo,
                    "timestamp": datetime.now(),
                })

            messages.success(request, f'Libro "{titulo}" creado exitosamente')
            return redirect("lista_libros")

        except Exception as e:
            messages.error(request, f"Error al crear libro: {str(e)}")

    return render(request, "libros/crear_libro.html")

# ==========================================
# VISTA: Editar Libro (MySQL + Mongo)
# ==========================================
def editar_libro(request, libro_id):
    libro = get_object_or_404(Libro, id=libro_id)

    if request.method == "POST":
        libro.titulo = request.POST.get("titulo")
        libro.autor = request.POST.get("autor")
        libro.isbn = request.POST.get("isbn")
        libro.fecha_publicacion = request.POST.get("fecha_publicacion")
        libro.precio = request.POST.get("precio")
        libro.stock = request.POST.get("stock", 0)
        libro.descripcion = request.POST.get("descripcion", "")

        try:
            libro.save()

            db_catalogo = get_mongo_db("catalogo")
            db_stats = get_mongo_db("estadisticas")
            db_logs = get_mongo_db("logs")

            if db_catalogo is not None:
                db_catalogo["libros"].update_one(
                    {"libro_id": int(libro_id)},
                    {"$set": {
                        "titulo": libro.titulo,
                        "autor": libro.autor,
                        "isbn": libro.isbn,
                        "updated_at": datetime.now(),
                    }}
                )

            if db_stats is not None:
                db_stats["estadisticas"].update_one(
                    {"libro_id": str(libro_id)},
                    {"$set": {"titulo": libro.titulo}}
                )

            if db_logs is not None:
                db_logs["logs"].insert_one({
                    "accion": "editar_libro",
                    "libro_id": str(libro_id),
                    "libro_titulo": libro.titulo,
                    "timestamp": datetime.now(),
                })

            messages.success(request, f'Libro "{libro.titulo}" actualizado')
            return redirect("detalle_libro", libro_id=libro_id)

        except Exception as e:
            messages.error(request, f"Error al actualizar: {str(e)}")

    return render(request, "libros/editar_libro.html", {"libro": libro})


# ==========================================
# VISTA: Eliminar Libro (MySQL + Mongo)
# ==========================================
def eliminar_libro(request, libro_id):
    libro = get_object_or_404(Libro, id=libro_id)

    if request.method == "POST":
        titulo = libro.titulo

        try:
            db_catalogo = get_mongo_db("catalogo")
            db_stats = get_mongo_db("estadisticas")
            db_logs = get_mongo_db("logs")

            # (opcional) archivar en mongo antes de borrar
            if db_catalogo is not None:
                db_catalogo["libros_eliminados"].insert_one({
                    "libro_id": int(libro_id),
                    "titulo": titulo,
                    "autor": libro.autor,
                    "isbn": libro.isbn,
                    "fecha_eliminacion": datetime.now(),
                })

            libro.delete()

            if db_stats is not None:
                db_stats["estadisticas"].update_one(
                    {"libro_id": str(libro_id)},
                    {"$set": {"eliminado": True, "fecha_eliminacion": datetime.now()}}
                )

            if db_logs is not None:
                db_logs["logs"].insert_one({
                    "accion": "eliminar_libro",
                    "libro_id": str(libro_id),
                    "libro_titulo": titulo,
                    "timestamp": datetime.now(),
                })

            messages.success(request, f'Libro "{titulo}" eliminado correctamente')
            return redirect("lista_libros")

        except Exception as e:
            messages.error(request, f"Error al eliminar: {str(e)}")

    return render(request, "libros/confirmar_eliminacion.html", {"libro": libro})


# ==========================================
# VISTA: Dashboard / Estadísticas
# ==========================================
def estadisticas(request):
    """
    Dashboard con métricas y gráficas.
    Combina datos agregados de MySQL y MongoDB.
    """
    total_libros_mysql = Libro.objects.count()
    total_stock_mysql = Libro.objects.aggregate(Sum("stock"))["stock__sum"] or 0

    db_catalogo = get_mongo_db("catalogo")
    db_stats = get_mongo_db("estadisticas")
    db_logs = get_mongo_db("logs")

    total_libros_mongo = (
        db_catalogo["libros"].count_documents({})
        if db_catalogo is not None
        else 0
    )

    top_vistos = []
    top_prestados = []
    logs_recientes = []

    if db_stats is not None:
        top_vistos = list(
            db_stats["estadisticas"]
            .find({"eliminado": {"$ne": True}})
            .sort("views", -1)
            .limit(10)
        )
        top_prestados = list(
            db_stats["estadisticas"]
            .find({"eliminado": {"$ne": True}})
            .sort("prestamos", -1)
            .limit(10)
        )

    if db_logs is not None:
        logs_recientes = list(
            db_logs["logs"].find().sort("timestamp", -1).limit(20)
        )
        db_logs["logs"].insert_one({
            "accion": "ver_estadisticas",
            "timestamp": datetime.now()
        })

    # Estas llaves son las que tu dashboard.html estaba usando
    context = {
        "total_prestamos_activos": 0,
        "total_prestamos_historico": 0,

        "total_libros": total_libros_mongo,
        "libros_disponibles": total_stock_mysql,  # placeholder

        "tendencia": None,

        # extras
        "total_libros_mysql": total_libros_mysql,
        "total_stock_mysql": total_stock_mysql,
        "top_vistos": top_vistos,
        "top_prestados": top_prestados,
        "logs_recientes": logs_recientes,
    }

    return render(request, "libros/dashboard.html", context)
