# ========================================
# ARCHIVO: biblioteca/mongo_utils.py
# Utilidades para conexión a MongoDB (multi-DB)
# ========================================

from pymongo import MongoClient
from django.conf import settings

_mongo_client = None
_mongo_dbs = {}  # cache por clave: logs/catalogo/estadisticas/usuarios


def get_mongo_client():
    global _mongo_client

    if getattr(settings, "MONGODB_ENABLED", False) is not True:
        return None

    if _mongo_client is None:
        uri = getattr(settings, "MONGODB_URI", "")
        if not uri:
            raise ValueError("MONGODB_URI está vacío. Revisa tu .env")
        _mongo_client = MongoClient(uri)

    return _mongo_client


def get_mongo_db(db_key: str = "catalogo"):
    global _mongo_dbs

    if getattr(settings, "MONGODB_ENABLED", False) is not True:
        return None

    if db_key in _mongo_dbs:
        return _mongo_dbs[db_key]

    # ✅ NO hagas: "and settings.MONGODB_DATABASES.get(db_key)"
    if hasattr(settings, "MONGODB_DATABASES"):
        db_obj = settings.MONGODB_DATABASES.get(db_key, None)
        if db_obj is not None:
            _mongo_dbs[db_key] = db_obj
            return db_obj

    client = get_mongo_client()
    if client is None:
        return None

    name_map = {
        "logs": getattr(settings, "MONGODB_DB_LOGS", None),
        "catalogo": getattr(settings, "MONGODB_DB_CATALOGO", None),
        "estadisticas": getattr(settings, "MONGODB_DB_ESTADISTICAS", None),
        "usuarios": getattr(settings, "MONGODB_DB_USUARIOS", None),
    }

    db_name = name_map.get(db_key)
    if not db_name:
        raise ValueError(f"No existe nombre de DB para '{db_key}'. Revisa tu settings/.env")

    db_obj = client[db_name]
    _mongo_dbs[db_key] = db_obj
    return db_obj


def close_mongo_connection():
    global _mongo_client, _mongo_dbs
    if _mongo_client is not None:
        _mongo_client.close()
    _mongo_client = None
    _mongo_dbs = {}
