#Peticiones a la API de NASA POWER
import socket 
import requests
import urllib3.util.connection as urllib3_cn
from clima_app.consulta import validar_rango_fechas, validar_coordenadas

#Truco de saltaar la ipv6 a 4
def allowed_gai_family():
    return socket.AF_INET

urllib3_cn.allowed_gai_family = allowed_gai_family

def consultar_clima(longitude, latitude, start_date, end_date):
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"

    start_date_good, end_date_good = validar_rango_fechas(start_date, end_date)
    longitude_good, latitude_good = validar_coordenadas(longitude, latitude)

    params = {
        "parameters": "T2M,PRECTOTCORR",
        "community": "RE",
        "longitude": longitude_good,
        "latitude": latitude_good,
        "start": start_date_good,
        "end": end_date_good,
        "format": "JSON"
    }

    response = requests.get(url, params=params, timeout=10)

    if response.status_code != 200:
        raise Exception(
            f"Error en la consulta a la API de NASA POWER: {response.status_code} - {response.text}"
            )
    
    return response.json()