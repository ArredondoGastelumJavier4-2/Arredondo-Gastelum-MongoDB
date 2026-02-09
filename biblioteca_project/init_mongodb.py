"""
Script para inicializar la estructura completa de MongoDB Atlas
Crea las 4 bases de datos con sus colecciones y documentos de ejemplo
"""

from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId

# ========================================
# 1. CONEXIÓN A MONGODB ATLAS
# ========================================

# Reemplaza con tu connection string real
MONGO_URI = "mongodb+srv://biblioteca_admin:Biblioteca2026!@bibliotecacluster.xxxxx.mongodb.net/?retryWrites=true&w=majority"

print("🔌 Conectando a MongoDB Atlas...")
client = MongoClient(MONGO_URI)

# Probar conexión
try:
    client.admin.command('ping')
    print("✅ Conexión exitosa a MongoDB Atlas")
except Exception as e:
    print(f"❌ Error de conexión: {e}")
    exit(1)

# ========================================
# 2. BASE DE DATOS 1: biblioteca_logs
# ========================================

print("\n📁 Creando Base de Datos: biblioteca_logs")
db_logs = client['biblioteca_logs']

# Colección 1: logs_actividad
logs_actividad = db_logs['logs_actividad']
logs_actividad.insert_many([
    {
        "timestamp": datetime.now(),
        "usuario": "admin",
        "accion": "LOGIN",
        "ip": "192.168.1.100",
        "detalles": "Inicio de sesión exitoso"
    },
    {
        "timestamp": datetime.now(),
        "usuario": "admin",
        "accion": "PRESTAMO_CREADO",
        "libro_id": 1,  # ← Campo común con MySQL
        "detalles": "Préstamo registrado"
    }
])
print("  ✅ logs_actividad creada (2 documentos)")

# Colección 2: logs_errores
logs_errores = db_logs['logs_errores']
logs_errores.insert_one({
    "timestamp": datetime.now(),
    "nivel": "ERROR",
    "modulo": "prestamos",
    "mensaje": "Libro no disponible en stock",
    "libro_id": 5,
    "stack_trace": "..."
})
print("  ✅ logs_errores creada")

# Colección 3: logs_auditoria
logs_auditoria = db_logs['logs_auditoria']
logs_auditoria.insert_one({
    "timestamp": datetime.now(),
    "usuario": "admin",
    "tabla": "prestamos",
    "accion": "UPDATE",
    "registro_id": 10,
    "cambios": {
        "campo": "estado",
        "valor_anterior": "activo",
        "valor_nuevo": "devuelto"
    }
})
print("  ✅ logs_auditoria creada")

# ========================================
# 3. BASE DE DATOS 2: biblioteca_catalogo
# ========================================

print("\n📁 Creando Base de Datos: biblioteca_catalogo")
db_catalogo = client['biblioteca_catalogo']

# Colección 1: libros (⚠️ IMPORTANTE: Campo libro_id para conectar con MySQL)
libros = db_catalogo['libros']
libros_data = [
    {
        "libro_id": 1,  # ← CAMPO COMÚN con MySQL (INT)
        "titulo": "Cien Años de Soledad",
        "isbn": "978-0307474728",
        "autor": {  # Subdocumento
            "nombre": "Gabriel García Márquez",
            "pais": "Colombia",
            "fecha_nacimiento": datetime(1927, 3, 6)
        },
        "categorias": ["Realismo Mágico", "Literatura Latinoamericana"],
        "editorial": "Penguin Random House",
        "año_publicacion": 1967,
        "stock": 10,
        "precio": 15.99,
        "disponible": True,
        "portada_url": "https://example.com/cien-anos.jpg",
        "descripcion": "Historia de la familia Buendía...",
        "paginas": 417,
        "idioma": "Español"
    },
    {
        "libro_id": 2,  # ← CAMPO COMÚN
        "titulo": "Don Quijote de la Mancha",
        "isbn": "978-0060934347",
        "autor": {
            "nombre": "Miguel de Cervantes",
            "pais": "España",
            "fecha_nacimiento": datetime(1547, 9, 29)
        },
        "categorias": ["Clásicos", "Novela"],
        "editorial": "Editorial Planeta",
        "año_publicacion": 1605,
        "stock": 5,
        "precio": 18.99,
        "disponible": True,
        "formato_ebook": True,  # Campo flexible (no todos lo tienen)
        "paginas": 863,
        "idioma": "Español"
    },
    {
        "libro_id": 3,
        "titulo": "1984",
        "isbn": "978-0451524935",
        "autor": {
            "nombre": "George Orwell",
            "pais": "Reino Unido"
        },
        "categorias": ["Distopía", "Ciencia Ficción"],
        "stock": 8,
        "precio": 12.99,
        "disponible": True,
        "audiobook_disponible": True  # Otro campo flexible
    }
]
libros.insert_many(libros_data)
print(f"  ✅ libros creada ({len(libros_data)} documentos)")

# Colección 2: autores
autores = db_catalogo['autores']
autores.insert_many([
    {
        "nombre_completo": "Gabriel García Márquez",
        "pais": "Colombia",
        "biografia": "Premio Nobel de Literatura 1982...",
        "libros_escritos": [1]  # Referencias a libro_id
    },
    {
        "nombre_completo": "Miguel de Cervantes",
        "pais": "España",
        "biografia": "Autor del Quijote...",
        "libros_escritos": [2]
    }
])
print("  ✅ autores creada")

# Colección 3: categorias
categorias = db_catalogo['categorias']
categorias.insert_many([
    {"nombre": "Realismo Mágico", "descripcion": "Narrativa con elementos mágicos"},
    {"nombre": "Clásicos", "descripcion": "Obras literarias atemporales"},
    {"nombre": "Distopía", "descripcion": "Sociedades futuras opresivas"}
])
print("  ✅ categorias creada")

# Colección 4: reseñas
reseñas = db_catalogo['reseñas']
reseñas.insert_many([
    {
        "libro_id": 1,  # ← CAMPO COMÚN
        "usuario": "juan123",
        "calificacion": 5,
        "comentario": "Una obra maestra de la literatura",
        "fecha": datetime.now(),
        "likes": 15
    },
    {
        "libro_id": 2,
        "usuario": "maria456",
        "calificacion": 4,
        "comentario": "Clásico imprescindible",
        "fecha": datetime.now()
    }
])
print("  ✅ reseñas creada")

# ========================================
# 4. BASE DE DATOS 3: biblioteca_usuarios
# ========================================

print("\n📁 Creando Base de Datos: biblioteca_usuarios")
db_usuarios = client['biblioteca_usuarios']

# Colección 1: usuarios
usuarios = db_usuarios['usuarios']
usuarios.insert_many([
    {
        "usuario_id": 1,  # Referencia al auth_user de MySQL
        "username": "admin",
        "perfil": {
            "foto_url": "https://example.com/admin.jpg",
            "biografia": "Administrador del sistema",
            "generos_favoritos": ["Realismo Mágico", "Ciencia Ficción"]
        },
        "historial_lectura": [
            {"libro_id": 1, "fecha_inicio": datetime(2026, 1, 15), "terminado": True},
            {"libro_id": 3, "fecha_inicio": datetime(2026, 1, 20), "terminado": False}
        ]
    }
])
print("  ✅ usuarios creada")

# Colección 2: sesiones
sesiones = db_usuarios['sesiones']
sesiones.insert_one({
    "usuario_id": 1,
    "token": "abc123xyz789",
    "inicio": datetime.now(),
    "activa": True,
    "ip": "192.168.1.100"
})
print("  ✅ sesiones creada")

# Colección 3: preferencias
preferencias = db_usuarios['preferencias']
preferencias.insert_one({
    "usuario_id": 1,
    "notificaciones_email": True,
    "tema": "oscuro",
    "idioma": "es"
})
print("  ✅ preferencias creada")

# ========================================
# 5. BASE DE DATOS 4: biblioteca_estadisticas
# ========================================

print("\n📁 Creando Base de Datos: biblioteca_estadisticas")
db_estadisticas = client['biblioteca_estadisticas']

# Colección 1: visitas
visitas = db_estadisticas['visitas']
visitas.insert_many([
    {
        "fecha": datetime(2026, 1, 29),
        "total_visitas": 120,
        "paginas_vistas": 450,
        "usuarios_unicos": 85
    },
    {
        "fecha": datetime(2026, 1, 30),
        "total_visitas": 135,
        "paginas_vistas": 480,
        "usuarios_unicos": 95
    }
])
print("  ✅ visitas creada")

# Colección 2: prestamos (estadísticas de préstamos)
prestamos_stats = db_estadisticas['prestamos']
prestamos_stats.insert_many([
    {
        "fecha": datetime(2026, 1, 30),
        "libro_id": 1,  # ← CAMPO COMÚN
        "total_prestamos": 15,
        "promedio_dias_prestamo": 12
    },
    {
        "fecha": datetime(2026, 1, 30),
        "libro_id": 2,
        "total_prestamos": 8,
        "promedio_dias_prestamo": 10
    }
])
print("  ✅ prestamos (stats) creada")

# Colección 3: tendencias
tendencias = db_estadisticas['tendencias']
tendencias.insert_one({
    "periodo": "enero_2026",
    "libros_mas_prestados": [
        {"libro_id": 1, "cantidad": 15},
        {"libro_id": 3, "cantidad": 12},
        {"libro_id": 2, "cantidad": 8}
    ],
    "categorias_populares": ["Realismo Mágico", "Distopía"]
})
print("  ✅ tendencias creada")

# ========================================
# 6. RESUMEN FINAL
# ========================================

print("\n" + "="*60)
print("✅ INICIALIZACIÓN COMPLETADA")
print("="*60)

# Listar todas las bases de datos creadas
dbs = client.list_database_names()
print(f"\n📊 Bases de datos en el cluster: {len(dbs)}")
for db in dbs:
    if 'biblioteca' in db:
        collections = client[db].list_collection_names()
        print(f"  📁 {db}")
        for col in collections:
            count = client[db][col].count_documents({})
            print(f"     ├── {col} ({count} documentos)")

# Calcular uso de almacenamiento
print("\n💾 Uso de Almacenamiento:")
total_size = 0
for db_name in ['biblioteca_logs', 'biblioteca_catalogo', 
                 'biblioteca_usuarios', 'biblioteca_estadisticas']:
    stats = client[db_name].command("dbStats")
    size_mb = stats['dataSize'] / (1024 * 1024)
    total_size += size_mb
    print(f"  📊 {db_name}: {size_mb:.2f} MB")

print(f"\n  🎯 Total usado: {total_size:.2f} MB / 512 MB ({(total_size/512)*100:.1f}%)")

client.close()
print("\n🔒 Conexión cerrada")