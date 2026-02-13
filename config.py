"""
Archivo de Configuración
"""

import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()


class Config:
    """Configuración base para Flask y Wompi"""

    def __init__(self):
        # ----------------------------
        # Flask
        # ----------------------------
        self.SECRET_KEY = os.getenv('SECRET_KEY', os.urandom(24))
        self.DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

        # ----------------------------
        # Wompi - Test
        # ----------------------------
        self.WOMPI_PUBLIC_KEY_TEST = os.getenv(
            'WOMPI_PUBLIC_KEY_TEST', 'pub_test_tu_llave_publica'
        )
        self.WOMPI_PRIVATE_KEY_TEST = os.getenv(
            'WOMPI_PRIVATE_KEY_TEST', 'prv_test_tu_llave_privada'
        )
        self.WOMPI_EVENTS_SECRET_TEST = os.getenv(
            'WOMPI_EVENTS_SECRET_TEST', 'evt_test_tu_llave'
        )

        # ----------------------------
        # Wompi - Producción
        # ----------------------------
        self.WOMPI_PUBLIC_KEY_PROD = os.getenv(
            'WOMPI_PUBLIC_KEY_PROD', 'pub_prod_tu_llave_publica'
        )
        self.WOMPI_PRIVATE_KEY_PROD = os.getenv(
            'WOMPI_PRIVATE_KEY_PROD', 'prv_prod_tu_llave_privada'
        )
        self.WOMPI_EVENTS_SECRET_PROD = os.getenv(
            'WOMPI_EVENTS_SECRET_PROD', 'evt_prod_tu_llave'
        )

        # ----------------------------
        # Modo (True = Test, False = Producción)
        # ----------------------------
        self.WOMPI_TEST_MODE = os.getenv('WOMPI_TEST_MODE', 'True').lower() == 'true'

        # ----------------------------
        # URL base de la app
        # ----------------------------
        self.BASE_URL = os.getenv('BASE_URL', 'http://localhost:5000')

    # ----------------------------
    # Propiedades dinámicas según modo
    # ----------------------------
    @property
    def WOMPI_PUBLIC_KEY(self):
        return self.WOMPI_PUBLIC_KEY_TEST if self.WOMPI_TEST_MODE else self.WOMPI_PUBLIC_KEY_PROD

    @property
    def WOMPI_PRIVATE_KEY(self):
        return self.WOMPI_PRIVATE_KEY_TEST if self.WOMPI_TEST_MODE else self.WOMPI_PRIVATE_KEY_PROD

    @property
    def WOMPI_EVENTS_SECRET(self):
        return self.WOMPI_EVENTS_SECRET_TEST if self.WOMPI_TEST_MODE else self.WOMPI_EVENTS_SECRET_PROD
