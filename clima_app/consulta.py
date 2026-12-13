#Los parametros de consulta de la API de NASA POWER
from datetime import datetime, date

class ErrorPowerAPI(Exception):
    """Clase base para errores de la API de NASA POWER."""

def validar_rango_fechas(start_date, end_date):
    """
    Valida que las fechas de inicio y fin estén en el formato correcto (YYYYMMDD) y que la fecha de inicio sea anterior a la fecha de fin.
    
    Args:
        start_date (str): Fecha de inicio en formato YYYYMMDD.
        end_date (str): Fecha de fin en formato YYYYMMDD.
        
    Returns:
        tuple: Las fechas validadas.
    """
    try:
        fecha_inicio_valida = datetime.strptime(start_date, "%Y%m%d")
        fecha_fin_valida = datetime.strptime(end_date, "%Y%m%d")
    except Exception as e:
       raise ValueError(f"Formato de fecha inválido: {e}") from e

    if fecha_inicio_valida.strftime("%Y%m%d") != start_date or fecha_fin_valida.strftime("%Y%m%d") != end_date:
        raise ValueError("Formato de fecha inválido. Debe ser YYYYMMDD.")
    if fecha_inicio_valida > fecha_fin_valida:
        raise ValueError("La fecha de inicio debe ser anterior a la fecha de fin.")
    
    return fecha_inicio_valida.strftime("%Y%m%d"), fecha_fin_valida.strftime("%Y%m%d")

def validar_coordenadas(longitude, latitude):
    """
    Valida que las coordenadas de longitud y latitud estén dentro de los rangos válidos.
    
    Args:
        longitude (float): Longitud en grados (-180 a 180).
        latitude (float): Latitud en grados (-90 a 90).
        
    Returns:
        tuple: Las coordenadas validadas.
    """
    try:
        longitud_valida = float(longitude)
        latitud_valida = float(latitude)
    except (ValueError, TypeError) as e:
        raise ValueError("Las coordenadas deben ser números.") from e
    
    if not (-180 <= longitud_valida <= 180):
        raise ValueError("La longitud debe estar entre -180 y 180 grados.")
    if not (-90 <= latitud_valida <= 90):
        raise ValueError("La latitud debe estar entre -90 y 90 grados.")
    
    return longitud_valida, latitud_valida