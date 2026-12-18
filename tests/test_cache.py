import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import clima_app.cache as cache_mod
from clima_app.consulta import ErrorPowerAPI
from clima_app.procesamiento import procesar_datos_clima


class TestCache(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.ruta_temp = Path(self.tmp_dir.name)
        self.patcher = patch.object(cache_mod, "CARPETA_DATOS", self.ruta_temp)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.tmp_dir.cleanup()

    def test_rango_parcial_10_guardados_vs_15_pedidos(self):
        reloj = datetime(2026, 12, 18, 10, 0)
        dias_10 = {f"202401{d:02d}": 24.0 + d * 0.1 for d in range(1, 11)}
        series = procesar_datos_clima({"properties": {"parameter": {"T2M": dias_10}}}, community="RE")
        cache_mod.guardar_cache("villavicencio", series, pedido_hasta="20240110", ahora=reloj)

        res = cache_mod.leer_serie_rango(
            "Villavicencio", "RE", "T2M", "20240101", "20240115", ahora=reloj
        )
        self.assertEqual(len(res["disponibles"]), 10)
        self.assertEqual(
            res["faltantes"],
            ["20240111", "20240112", "20240113", "20240114", "20240115"],
        )

    def test_dias_futuros_cubiertos_por_pedido_hasta(self):
        reloj = datetime(2026, 12, 18, 10, 0)
        dias_dic = {f"202612{d:02d}": 25.0 for d in range(1, 15)}
        series = procesar_datos_clima({"properties": {"parameter": {"T2M": dias_dic}}}, community="RE")
        cache_mod.guardar_cache("villavicencio", series, pedido_hasta="20261231", ahora=reloj)

        res = cache_mod.leer_serie_rango(
            "villavicencio", "RE", "T2M", "20261201", "20261231", ahora=reloj
        )
        self.assertEqual(res["faltantes"], [])

    def test_caducidad_unificada_con_mismo_reloj(self):
        t0 = datetime(2026, 12, 18, 10, 0)
        t_vencido = datetime(2026, 12, 20, 10, 0)  # +2 días (> CACHE_TTL)

        dias = {"20261210": 24.0, "20261217": 26.0}  # 10 es histórico; 17 es reciente
        series = procesar_datos_clima({"properties": {"parameter": {"T2M": dias}}}, community="RE")
        cache_mod.guardar_cache("villavicencio", series, pedido_hasta="20261217", ahora=t0)

        res = cache_mod.leer_serie_rango(
            "villavicencio", "RE", "T2M", "20261210", "20261210", ahora=t_vencido
        )
        self.assertEqual(res["faltantes"], [])  # Histórico no caduca

        res_reciente = cache_mod.leer_serie_rango(
            "villavicencio", "RE", "T2M", "20261217", "20261217", ahora=t_vencido
        )
        self.assertEqual(res_reciente["faltantes"], ["20261217"])  # Reciente sí caduca

    def test_valida_community_y_parametro(self):
        with self.assertRaises(ErrorPowerAPI):
            cache_mod.leer_serie_rango("Villavicencio", "Re", "T2M", "20260101", "20260105")
        with self.assertRaises(ErrorPowerAPI):
            cache_mod.leer_serie_rango("Villavicencio", "RE", "T2M ", "20260101", "20260105")

    def test_respalda_json_que_no_es_diccionario(self):
        ruta = self.ruta_temp / "villavicencio.json"
        ruta.write_text(json.dumps([1, 2, 3]), encoding="utf-8")

        datos = cache_mod.cargar_cache("Villavicencio")
        self.assertEqual(datos["series"], {})
        respaldos = list(self.ruta_temp.glob("villavicencio.json.corrupto_*"))
        self.assertEqual(len(respaldos), 1)