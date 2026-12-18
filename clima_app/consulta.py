from datetime import datetime
import unicodedata


class ErrorPowerAPI(Exception):
    """Clase base para errores de la API de NASA POWER."""


ciudades = {
    "Bogotá": {"archivo": "bogota.json", "lat": 4.7110, "lon": -74.0721, "msnm": 2640},
    "Medellín": {"archivo": "medellin.json", "lat": 6.2442, "lon": -75.5812, "msnm": 1495},
    "Villavicencio": {"archivo": "villavicencio.json", "lat": 4.1420, "lon": -73.6266, "msnm": 467},
    "Cali": {"archivo": "cali.json", "lat": 3.4516, "lon": -76.5320, "msnm": 1018},
    "Barranquilla": {"archivo": "barranquilla.json", "lat": 10.9685, "lon": -74.7813, "msnm": 18},
    "Cúcuta": {"archivo": "cucuta.json", "lat": 7.8891, "lon": -72.4969, "msnm": 320},
}


def _normalizar_texto(texto):
    """Quita espacios, tildes y pasa a minúsculas para comparar nombres."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFD", texto.strip().lower())
        if unicodedata.category(c) != "Mn"
    )
    return sin_tildes


def validar_ciudades(ciudad):
    if not isinstance(ciudad, str) or not ciudad.strip():
        raise ErrorPowerAPI("El nombre de la ciudad debe ser un texto no vacío.")

    buscada = _normalizar_texto(ciudad)
    for nombre_oficial, info in ciudades.items():
        if _normalizar_texto(nombre_oficial) == buscada:
            return {"nombre": nombre_oficial, **info}

    raise ErrorPowerAPI(
        f"La ciudad '{ciudad}' no está disponible. Ciudades disponibles: {', '.join(ciudades.keys())}."
    )


def validar_parametros(parametros):
    parametros_validos = ["T2M", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN"]
    if parametros not in parametros_validos:
        raise ErrorPowerAPI(
            f"El parámetro '{parametros}' no es válido. Parámetros válidos: {', '.join(parametros_validos)}."
        )
    return parametros


def validar_community(community):
    """Valida que la comunidad sea 'RE' (Energías Renovables) o 'AG' (Agroclimatología)."""
    comunidades_validas = ["RE", "AG"]
    if community not in comunidades_validas:
        raise ErrorPowerAPI(
            f"La comunidad '{community}' no es válida. Comunidades válidas: {', '.join(comunidades_validas)}."
        )
    return community


def validar_rango_fechas(start_date, end_date):
    try:
        fecha_inicio = datetime.strptime(start_date, "%Y%m%d")
        fecha_fin = datetime.strptime(end_date, "%Y%m%d")
    except Exception as e:
        raise ErrorPowerAPI(f"Formato de fecha inválido (use YYYYMMDD): {e}") from e

    if fecha_inicio.strftime("%Y%m%d") != start_date or fecha_fin.strftime("%Y%m%d") != end_date:
        raise ErrorPowerAPI("Formato de fecha inválido. Debe ser YYYYMMDD.")
    if fecha_inicio > fecha_fin:
        raise ErrorPowerAPI("La fecha de inicio debe ser anterior o igual a la fecha de fin.")

    return fecha_inicio.strftime("%Y%m%d"), fecha_fin.strftime("%Y%m%d")


def validar_coordenadas(longitude, latitude):
    try:
        lon = float(longitude)
        lat = float(latitude)
    except (ValueError, TypeError) as e:
        raise ErrorPowerAPI("Las coordenadas deben ser números.") from e

    if not (-180 <= lon <= 180):
        raise ErrorPowerAPI("La longitud debe estar entre -180 y 180 grados.")
    if not (-90 <= lat <= 90):
        raise ErrorPowerAPI("La latitud debe estar entre -90 y 90 grados.")

    return lon, lat