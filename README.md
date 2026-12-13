# Clima-NASA-POWER
Proyecto Personal de Consulta meteoroligica y radiación solar por medio de POWER de la nasa con fin de aprendizaje

## Limitaciones conocidas de los datos

### Sesgo de temperatura por elevación de grilla (Piedemonte Llanero)
Los datos diarios descargados de la API de **NASA POWER** (fuente MERRA-2, resolución espacial ~0.5° × 0.625°) arrojan una temperatura media (`T2M`) de **19,12 °C** para el periodo 2005–2024 en las coordenadas de Villavicencio (`4.13238, -73.62564`), un valor aproximadamente 6 °C inferior a la temperatura real de la ciudad (~25 °C).

- **Causa:** Debido a la ubicación de Villavicencio en el piedemonte de la Cordillera Oriental, la celda de la grilla satelital promedia zonas montañosas y asigna una elevación de **1.391 m s. n. m.** en lugar de los **~467 m s. n. m.** reales de la ciudad.
- **Verificación realizada:** Se probó el parámetro `site-elevation=467` en la consulta a la API para el año 2024 y se confirmó que no modifica los valores de `T2M` (19,8 °C) ni de `PRECTOTCORR` (2727,38 mm).
- **Implicación y mitigación:** Las series de NASA POWER son útiles para analizar tendencias, anomalías y estacionalidad (por ejemplo, el ciclo anual de lluvias), pero **no deben usarse como temperatura absoluta de superficie sin calibración**. Como trabajo futuro / siguiente fase, se contrastarán y calibrarán estos registros con datos oficiales de estaciones en tierra del **IDEAM** (p. ej., estación *Aeropuerto Vanguardia* en Villavicencio).