#!/usr/bin/env python3
"""
Script principal para ejecutar la aplicación
"""

import os
import sys

# Agregar directorio app al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

from app.main import app

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("🚀 SERVIDOR WOMPI - INTEGRACIÓN DE PAGOS")
    print("=" * 70)
    print("\n📍 Accede a la aplicación en: http://localhost:5000")
    print("\n💳 Funcionalidades:")
    print("   ✓ Formulario de pago")
    print("   ✓ Redirección automática a Wompi")
    print("   ✓ Página de confirmación")
    print("   ✓ Webhook para notificaciones")
    print("\n🧪 Modo de prueba: ACTIVO")
    print("   Tarjeta de prueba: 4242 4242 4242 4242")
    print("   CVC: 123 | Fecha: 12/25")
    print("\n" + "=" * 70 + "\n")

    app.run(debug=True, host="0.0.0.0", port=5000)
