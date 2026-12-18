from pathlib import Path
from datetime import datetime, date, timedelta
import json
from clima_app.consulta import (
    validar_ciudades, 
    validar_rango_fechas, 
    validar_community, 
    validar_parametros
)

CACHE_TTL = timedelta(days=1)
RETRASO_POWER = 4  # Verifica este valor en la documentación de NASA POWER (Data Latency)
CARPETA_DATOS = Path(__file__).resolve().parent.parent / "datos"


class CacheError(Exception):
    """Clase base para errores relacionados con la caché."""

def _resolver_reloj(ahora):
    if ahora is None:
        return datetime.now()
    if isinstance(ahora, date) and not isinstance (ahora, datetime):
        return ahora

def _estructura_vacia(info_ciudad):
    return {
        "ciudad": info_ciudad["nombre"],
        "lat": info_ciudad["lat"],
        "lon": info_ciudad["lon"],
        "msnm": info_ciudad["msnm"],
        "series": {},
    }


def _generar_fechas(start_date, end_date):
    inicio = datetime.strptime(start_date, "%Y%m%d").date()
    fin = datetime.strptime(end_date, "%Y%m%d").date()
    dias = (fin - inicio).days + 1
    return [(inicio + timedelta(days=i)).strftime("%Y%m%d") for i in range(dias)]


def obtener_ruta_cache(ciudad):
    CARPETA_DATOS.mkdir(parents=True, exist_ok=True)
    info_ciudad = validar_ciudades(ciudad)
    return CARPETA_DATOS / info_ciudad["archivo"]


def cargar_cache(ciudad):
    """Carga el caché de una ciudad. Respalda el archivo si está corrupto y valida coordenadas."""
    ruta_cache = obtener_ruta_cache(ciudad)
    info_ciudad = validar_ciudades(ciudad)

    if ruta_cache.exists():
        try:
            with open(ruta_cache, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
            if not isinstance(datos, dict):
                raise ValueError("El contenido del archivo no es un diccionario válido.")
            # Si cambiaron las coordenadas en el catálogo, descartar el caché viejo
            if datos.get("lat") == info_ciudad["lat"] and datos.get("lon") == info_ciudad["lon"]:
                return datos
        except json.JSONDecodeError:
            sello = datetime.now().strftime("%Y%m%d_%H%M%S")
            respaldo = ruta_cache.with_name(f"{ruta_cache.name}.corrupto_{sello}")
            ruta_cache.replace(respaldo)

    return _estructura_vacia(info_ciudad)


def guardar_cache(ciudad, datos_actualizados, pedido_hasta=None, ahora=None):
    """Fusiona las series nuevas con las existentes y escribe de forma atómica."""
    cache_ciudad = cargar_cache(ciudad)
    reloj = _resolver_reloj(ahora)
    ahora_iso = datetime.now().isoformat()

    for clave_serie, contenido_nuevo in datos_actualizados.items():
        serie_existente = cache_ciudad["series"].get(clave_serie)

        if serie_existente:
            dias_combinados = dict(serie_existente["dias"])
            dias_combinados.update(contenido_nuevo["dias"])
            fechas_ordenadas = sorted(dias_combinados.keys())
            anterior_pedido_hasta = serie_existente.get("pedido_hasta", fechas_ordenadas[-1])
        else:
            dias_combinados = dict(contenido_nuevo["dias"])
            fechas_ordenadas = sorted(dias_combinados.keys())
            anterior_pedido_hasta = fechas_ordenadas[-1]

        nuevo_pedido_hasta = max(
            anterior_pedido_hasta,
            fechas_ordenadas[-1],
            pedido_hasta or fechas_ordenadas[-1],
        )

        cache_ciudad["series"][clave_serie] = {
            "cubre": {
                "inicio": fechas_ordenadas[0],
                "fin": fechas_ordenadas[-1],
            },
            "pedido_hasta": nuevo_pedido_hasta,
            "tiempo_guardado": ahora_iso,
            "dias": {f: dias_combinados[f] for f in fechas_ordenadas},
        }

    cache_ciudad["fecha_guardado"] = ahora_iso

    # Escritura segura: primero en archivo temporal y luego reemplazo atómico
    ruta_cache = obtener_ruta_cache(ciudad)
    ruta_temporal = ruta_cache.with_suffix(".json.tmp")
    with open(ruta_temporal, "w", encoding="utf-8") as archivo:
        json.dump(cache_ciudad, archivo, indent=4, ensure_ascii=False)
    ruta_temporal.replace(ruta_cache)


def leer_serie_rango(ciudad, community, parametro, start_date, end_date, ahora=None):
    """
    Consulta el caché para una serie y rango de fechas.

    Returns:
        dict: {
            "disponibles": {fecha: valor, ...},
            "faltantes": [fecha, ...]
        }
    """
    community = validar_community(community)
    parametro = validar_parametros(parametro)
    start_ok, end_ok = validar_rango_fechas(start_date, end_date)
    
    fechas_pedidas = _generar_fechas(start_ok, end_ok)
    clave_serie = f"{community}|{parametro}"

    cache_ciudad = cargar_cache(ciudad)
    serie = cache_ciudad["series"].get(clave_serie)

    if not serie:
        return {"disponibles": {}, "faltantes": fechas_pedidas}

    reloj = _resolver_reloj(ahora)
    limite_permanente = (reloj - timedelta(days=RETRASO_POWER)).strftime("%Y%m%d")

    tiempo_guardado = datetime.fromisoformat(serie["tiempo_guardado"])
    ttl_vigente = (datetime.now() - tiempo_guardado) < CACHE_TTL

    dias_guardados = serie["dias"]
    pedido_hasta = serie.get("pedido_hasta", serie["cubre"]["fin"])
    inicio_guardado = serie["cubre"]["inicio"]

    disponibles = {}
    faltantes = []

    for fecha in fechas_pedidas:
        es_historica = fecha <= limite_permanente

        if fecha in dias_guardados:
            if es_historica or ttl_vigente:
                disponibles[fecha] = dias_guardados[fecha]
            else:
                # Día reciente cuya caché ya venció: necesita refrescarse
                faltantes.append(fecha)
        else:
            # Si la fecha es reciente/futura pero ya fue cubierta por un pedido vigente, no la vuelve a pedir
            cubierta_por_pedido = (inicio_guardado <= fecha <= pedido_hasta) and (fecha > limite_permanente)
            if cubierta_por_pedido and ttl_vigente:
                continue
            faltantes.append(fecha)

    return {"disponibles": disponibles, "faltantes": faltantes}