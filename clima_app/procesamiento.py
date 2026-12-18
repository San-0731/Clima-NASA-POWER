from clima_app.consulta import ErrorPowerAPI

def procesar_datos_clima(datos_crudos, community="RE"):
    """
    Transforma la respuesta JSON cruda de NASA POWER en series limpias por parámetro.

    Args:
        datos_crudos (dict): Respuesta JSON de la API de NASA POWER.
        community (str): Comunidad usada en la consulta (ej. 'RE', 'AG').

    Returns:
        dict: Diccionario indexado por 'community|parametro' con rango cubierto y días limpios.
    """
    if not isinstance(datos_crudos, dict):
        raise ErrorPowerAPI("La respuesta de la API no tiene un formato de diccionario válido.")

    parametros_crudos = datos_crudos.get("properties", {}).get("parameter")
    if not parametros_crudos or not isinstance(parametros_crudos, dict):
        raise ErrorPowerAPI("La respuesta de NASA POWER no contiene datos en 'properties.parameter'.")

    series_procesadas = {}

    for nombre_param, serie_dias in parametros_crudos.items():
        if not isinstance(serie_dias, dict) or not serie_dias:
            continue

        # Ordenar fechas cronológicamente (YYYYMMDD permite orden alfabético directo)
        fechas_ordenadas = sorted(serie_dias.keys())
        dias_limpios = {}

        for fecha in fechas_ordenadas:
            valor = serie_dias[fecha]
            # NASA POWER usa -999 o -999.0 para datos faltantes; los ceros (0.0) sí son válidos
            if valor == -999 or valor == -999.0:
                dias_limpios[fecha] = None
            else:
                dias_limpios[fecha] = valor

        clave_serie = f"{community}|{nombre_param}"
        series_procesadas[clave_serie] = {
            "cubre": {
                "inicio": fechas_ordenadas[0],
                "fin": fechas_ordenadas[-1],
            },
            "dias": dias_limpios,
        }

    if not series_procesadas:
        raise ErrorPowerAPI("No se encontraron series válidas para procesar.")

    return series_procesadas
