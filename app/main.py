"""
Aplicación Flask - Integración Wompi con Redirección
Detecta automáticamente sandbox o producción según tu .env
"""

from flask import Flask, render_template, request, redirect, jsonify, session
import os
import sys

# ----------------------------
# Asegurar que Python encuentre config.py
# ----------------------------
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from wompi_client import WompiClient

# ----------------------------
# Inicializar configuración
# ----------------------------
config = Config()

app = Flask(
    __name__, 
    template_folder='../templates',
    static_folder='../static'
)

app.secret_key = config.SECRET_KEY
BASE_URL = config.BASE_URL

# ----------------------------
# Inicializar cliente Wompi
# ----------------------------
wompi = WompiClient(
    public_key=config.WOMPI_PUBLIC_KEY,
    private_key=config.WOMPI_PRIVATE_KEY,
    test_mode=config.WOMPI_TEST_MODE
)

# ----------------------------
# Rutas
# ----------------------------
@app.route('/')
def index():
    """Página principal con formulario de pago"""
    return render_template('index.html')


@app.route('/crear-pago', methods=['POST'])
def crear_pago():
    """Crea una transacción y redirige al checkout de Wompi"""
    try:
        data = request.form
        
        # --- Datos del cliente ---
        customer_email = data.get('email')
        customer_name = data.get('name')
        customer_phone = data.get('phone')
        
        if not customer_email:
            return render_template('error.html', error="El correo del cliente es obligatorio")
        
        # --- Datos del producto/servicio ---
        product_name = data.get('product_name', 'Producto')
        amount = float(data.get('amount', 0))
        if amount <= 0:
            return render_template('error.html', error="El monto debe ser mayor que 0")
        
        # --- Generar referencia única ---
        reference = wompi.generar_referencia_unica("ORDER")
        
        # --- URL de retorno ---
        redirect_url = f"{BASE_URL}/confirmacion"
        
        # --- Crear transacción ---
        payload = {
            "amount_in_cents": wompi.formatear_monto(amount),
            "currency": "COP",
            "customer_email": customer_email,
            "reference": reference,
            "redirect_url": redirect_url,
            "customer_data": {
                "full_name": customer_name,
                "phone_number": customer_phone
            }
        }

        print("Payload a enviar a Wompi:", payload)
        
        resultado = wompi.crear_transaccion_con_redireccion(
            amount_in_cents=payload["amount_in_cents"],
            currency=payload["currency"],
            customer_email=payload["customer_email"],
            reference=payload["reference"],
            redirect_url=payload["redirect_url"],
            customer_data=payload["customer_data"]
        )
        
        if resultado.get("success") and resultado.get("payment_link_url"):
            # Guardar datos en sesión
            session['transaction_id'] = resultado['transaction_id']
            session['reference'] = resultado['reference']
            session['amount'] = amount
            session['product_name'] = product_name
            
            # Redirigir al checkout de Wompi
            return redirect(resultado['payment_link_url'])
        else:
            error = resultado.get("error", "Error desconocido")
            return render_template('error.html', error=error)
        
    except Exception as e:
        return render_template('error.html', error=str(e))


@app.route('/confirmacion')
def confirmacion():
    """Página de confirmación después del pago"""
    transaction_id = request.args.get('id') or session.get('transaction_id')
    transaction_data = None

    if transaction_id:
        estado = wompi.consultar_transaccion(transaction_id)
        if 'data' in estado:
            transaction_data = estado['data']

    product_name = session.get('product_name', 'Producto')
    return render_template('confirmacion.html', transaction=transaction_data, product_name=product_name)


@app.route('/webhook/wompi', methods=['POST'])
def webhook_wompi():
    """Endpoint para recibir notificaciones de Wompi"""
    try:
        event_data = request.json
        event_type = event_data.get('event', {}).get('name')
        transaction_data = event_data.get('data', {}).get('transaction', {})

        print(f"Webhook recibido: {event_type}")
        print(f"Transaction ID: {transaction_data.get('id')}")
        print(f"Estado: {transaction_data.get('status')}")

        return jsonify({"status": "received"}), 200
    except Exception as e:
        print(f"Error en webhook: {str(e)}")
        return jsonify({"error": str(e)}), 400


@app.route('/consultar/<transaction_id>')
def consultar(transaction_id):
    """Consulta el estado de una transacción"""
    return jsonify(wompi.consultar_transaccion(transaction_id))


@app.route('/health')
def health():
    """Health check"""
    return jsonify({
        "status": "healthy",
        "service": "wompi-integration",
        "test_mode": wompi.test_mode
    })


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Servidor de Pagos Wompi")
    print("="*60)
    print(f"\n📍 URL: {BASE_URL}")
    print(f"💳 Modo: {'TEST (Sandbox)' if wompi.test_mode else 'PRODUCCIÓN'}")
    print(f"\n🔑 Public Key: {config.WOMPI_PUBLIC_KEY[:20]}...")
    print("\nPáginas disponibles:")
    print(f"  - Inicio: {BASE_URL}/")
    print(f"  - Confirmación: {BASE_URL}/confirmacion")
    print(f"  - Webhook: {BASE_URL}/webhook/wompi")
    print("\n" + "="*60 + "\n")

    app.run(debug=config.DEBUG, host='0.0.0.0', port=5000)
