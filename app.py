from flask import Flask, render_template, jsonify, request
import serial
import serial.tools.list_ports
import threading
import time

app = Flask(__name__)

arduino = None
estado_conexion = False
datos_actuales = {"peso": 0.0, "nivel": 0.0, "flujo": 0.0, "bomba": 0}
data_lock = threading.Lock()

# ========== HILO PARA LEER DATOS ==========
def leer_serial():
    global arduino, datos_actuales, estado_conexion
    while estado_conexion and arduino and arduino.is_open:
        try:
            if arduino.in_waiting > 0:
                linea = arduino.readline().decode('utf-8', errors='ignore').strip()
                if linea:
                    partes = linea.split(';')
                    datos_temp = {}
                    for p in partes:
                        if '=' in p:
                            k, v = p.split('=')
                            datos_temp[k.strip()] = v.strip()

                    with data_lock:
                        datos_actuales["peso"] = float(datos_temp.get("peso", datos_actuales["peso"]))
                        datos_actuales["nivel"] = float(datos_temp.get("nivel", datos_actuales["nivel"]))
                        datos_actuales["flujo"] = float(datos_temp.get("flujo", datos_actuales["flujo"]))
                        datos_actuales["bomba"] = int(datos_temp.get("bomba", datos_actuales["bomba"]))
        except Exception as e:
            print(f"⚠️ Error leyendo datos: {e}")
            time.sleep(1)

# ========== RUTAS FLASK ==========
@app.route('/')
def index():
    global estado_conexion, arduino
    # Asegura que al recargar esté desconectado
    if arduino and arduino.is_open:
        arduino.close()
    arduino = None
    estado_conexion = False
    return render_template('index.html')

@app.route('/puertos')
def listar_puertos():
    puertos = [p.device for p in serial.tools.list_ports.comports()]
    return jsonify(puertos)

@app.route('/conectar', methods=['POST'])
def conectar():
    global arduino, estado_conexion
    try:
        puerto = request.json.get("puerto")
        if arduino and arduino.is_open:
            arduino.close()
        arduino = serial.Serial(puerto, 9600, timeout=1)
        time.sleep(2)
        estado_conexion = True
        threading.Thread(target=leer_serial, daemon=True).start()
        return jsonify({"status": "ok", "msg": f"Conectado a {puerto}"})
    except Exception as e:
        estado_conexion = False
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/desconectar', methods=['POST'])
def desconectar():
    global arduino, estado_conexion
    if arduino and arduino.is_open:
        arduino.close()
    arduino = None
    estado_conexion = False
    return jsonify({"status": "ok", "msg": "Desconectado"})

@app.route('/estado')
def estado():
    return jsonify({"conectado": estado_conexion})

@app.route('/datos')
def obtener_datos():
    with data_lock:
        return jsonify(datos_actuales)

@app.route('/control', methods=['POST'])
def enviar_control():
    global arduino, estado_conexion
    if not estado_conexion or not arduino or not arduino.is_open:
        return jsonify({"status": "error", "msg": "Arduino no conectado"}), 400

    try:
        data = request.get_json()
        accion = data.get("accion")
        valor = data.get("valor")

        if accion == "cantidad":
            comando = f"CANTIDAD:{valor}\n"
        elif accion == "iniciar":
            comando = "INICIAR\n"
        else:
            return jsonify({"status": "error", "msg": "Acción desconocida"}), 400

        arduino.write(comando.encode())
        return jsonify({"status": "ok", "msg": f"Comando enviado: {accion}"})
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
67888888888888888888888888888889796