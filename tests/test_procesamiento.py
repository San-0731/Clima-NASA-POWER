import unittest
from clima_app.consulta import ErrorPowerAPI
from clima_app.procesamiento import procesar_datos_clima


class TestProcesamiento(unittest.TestCase):
    def test_limpia_999_conserva_cero_y_ordena_fechas(self):
        crudo = {
            "properties": {
                "parameter": {
                    "T2M": {"20260103": -999.0, "20260101": 25.1, "20260102": 24.8},
                    "PRECTOTCORR": {"20260102": 0.0, "20260101": 14.2, "20260103": -999},
                }
            }
        }
        res = procesar_datos_clima(crudo, community="RE")

        self.assertEqual(list(res["RE|T2M"]["dias"].keys()), ["20260101", "20260102", "20260103"])
        self.assertEqual(res["RE|T2M"]["cubre"], {"inicio": "20260101", "fin": "20260103"})
        self.assertIsNone(res["RE|T2M"]["dias"]["20260103"])
        self.assertEqual(res["RE|PRECTOTCORR"]["dias"]["20260102"], 0.0)

    def test_rechaza_json_invalido(self):
        with self.assertRaises(ErrorPowerAPI):
            procesar_datos_clima({"unexpected": {}})
        with self.assertRaises(ErrorPowerAPI):
            procesar_datos_clima(["no", "es", "diccionario"])