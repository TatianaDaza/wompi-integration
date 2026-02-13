"""
Cliente Wompi - Versión con Redirección a Plataforma de Pagos
"""

import requests
import hashlib
import time
from typing import Dict


class WompiClient:
    """Cliente para integración con Wompi"""

    SANDBOX_URL = "https://sandbox.wompi.co/v1"
    PRODUCTION_URL = "https://production.wompi.co/v1"

    def __init__(self, public_key: str, private_key: str = None, test_mode: bool = True):
        self.public_key = public_key
        self.private_key = private_key
        self.base_url = self.SANDBOX_URL if test_mode else self.PRODUCTION_URL
        self.test_mode = test_mode

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.public_key}",
            "Content-Type": "application/json"
        }

    # ------------------------------------------------------------------
    # ✅ MÉTODO REAL — REDIRIGE A TU CUENTA WOMPI
    # ------------------------------------------------------------------
    def crear_transaccion_con_redireccion(
        self,
        amount_in_cents: int,
        currency: str,
        customer_email: str,
        reference: str,
        redirect_url: str,
        customer_data: Dict = None
    ) -> Dict:
        """
        Crea una transacción real en Wompi y redirige al checkout
        """

        url = f"{self.base_url}/transactions"

        payload = {
            "amount_in_cents": amount_in_cents,
            "currency": currency,
            "customer_email": customer_email,
            "reference": reference,
            "redirect_url": redirect_url
        }

        if customer_data:
            payload["customer_data"] = customer_data

        response = requests.post(
            url,
            headers=self._get_headers(),
            json=payload
        )

        response.raise_for_status()
        data = response.json()

        return {
            "success": True,
            "transaction_id": data["data"]["id"],
            "reference": data["data"]["reference"],
            "payment_link_url": data["data"]["payment_link"]["permalink"]
        }

    # ------------------------------------------------------------------
    # 🧪 MÉTODO OPCIONAL — SIMULACIÓN (NO USAR EN PRODUCCIÓN)
    # ------------------------------------------------------------------
    def crear_transaccion_con_redireccion_simulada(self, reference: str) -> Dict:
        """
        Redirección de prueba (siempre rechazada)
        """

        payment_link = (
            "https://checkout.wompi.co/p/"
            "?public-key=pub_test_invalida"
            f"&reference={reference}"
            "&currency=COP"
            "&amount-in-cents=10000"
        )

        return {
            "success": True,
            "transaction_id": "REJECTED_SIMULATION",
            "reference": reference,
            "payment_link_url": payment_link
        }

    def crear_token_tarjeta(
        self,
        card_number: str,
        cvc: str,
        exp_month: str,
        exp_year: str,
        card_holder: str
    ) -> Dict:
        url = f"{self.base_url}/tokens/cards"

        payload = {
            "number": card_number.replace(" ", ""),
            "cvc": cvc,
            "exp_month": exp_month,
            "exp_year": exp_year,
            "card_holder": card_holder
        }

        response = requests.post(
            url,
            headers=self._get_headers(),
            json=payload
        )

        response.raise_for_status()
        return response.json()

    def consultar_transaccion(self, transaction_id: str) -> Dict:
        url = f"{self.base_url}/transactions/{transaction_id}"

        response = requests.get(url)
        response.raise_for_status()
        return response.json()

    def formatear_monto(self, amount: float) -> int:
        return int(amount * 100)

    def generar_referencia_unica(self, prefix: str = "REF") -> str:
        return f"{prefix}-{int(time.time() * 1000)}"

    def generar_firma_integridad(
        self,
        reference: str,
        amount_in_cents: int,
        currency: str = "COP"
    ) -> str:
        if not hasattr(self, 'integrity_secret'):
            return ""

        concat = f"{reference}{amount_in_cents}{currency}{self.integrity_secret}"
        return hashlib.sha256(concat.encode()).hexdigest()
