#Peticiones a la API de NASA POWER
import socket
import requests
import urllib3.util.connection as urllib3_cn
from clima_app.consulta import ErrorPowerAPI, validar_community, validar_parametros, validar_rango_fechas, validar_coordenadas

#Truco de saltaar la ipv6 a 4
def allowed_gai_family():
    return socket.AF_INET

urllib3_cn.allowed_gai_family = allowed_gai_family

def consultar_clima(longitude, latitude, start_date, end_date, parametros="T2M", community="RE"):
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"

    parametros = validar_parametros(parametros)
    community = validar_community(community)
    start_date_good, end_date_good = validar_rango_fechas(start_date, end_date)
    longitude_good, latitude_good = validar_coordenadas(longitude, latitude)

    params = {
        "parameters": parametros,
        "community": community,
        "longitude": longitude_good,
        "latitude": latitude_good,
        "start": start_date_good,
        "end": end_date_good,
        "format": "JSON"
    }

    try:
        response = requests.get(url, params=params, timeout=(5, 15))
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise ErrorPowerAPI(f"Error de red o HTTP al consultar NASA POWER: {e}") from e
    except ValueError as e:
        raise ErrorPowerAPI(f"Formato JSON no válido: {e}") from e
