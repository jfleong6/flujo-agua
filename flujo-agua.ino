#include <Arduino.h>

// 🧠 Pines del sensor ultrasónico
#define TRIG_PIN 3
#define ECHO_PIN 2

// ⚙️ Variables de sensores
float peso = 0.0;    // (Simulado por ahora)
float nivel = 0.0;   // En centímetros
float flujo = 0.0;   // (Simulado)
bool bomba = false;  // Estado de la bomba

// 💡 Parámetros del llenado
float cantidadObjetivo = 0.0;
unsigned long tiempoInicio = 0;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(8, OUTPUT); // Bomba (pin 8)
  digitalWrite(8, LOW);
}

// ================= FUNCIONES DE SENSOR =================

// Mide distancia con el ultrasónico
float medirDistanciaCM() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  long duracion = pulseIn(ECHO_PIN, HIGH, 30000); // timeout 30 ms
  float distancia = duracion * 0.0343 / 2; // cm
  return distancia;
}

// ================= LOOP PRINCIPAL =================
void loop() {
  // Lectura del sensor ultrasónico
  nivel = medirDistanciaCM();

  // Simulación de peso y flujo (puedes reemplazar con sensores reales)
  peso = random(100, 150) / 10.0;    // 10.0 a 15.0 kg
  flujo = random(5, 15) / 10.0;      // 0.5 a 1.5 L/s

  // Enviar datos al Flask en el formato esperado
  Serial.print("peso=");
  Serial.print(peso);
  Serial.print(";nivel=");
  Serial.print(nivel);
  Serial.print(";flujo=");
  Serial.print(flujo);
  Serial.print(";bomba=");
  Serial.println(bomba ? 1 : 0);

  // ================= LECTURA DE COMANDOS =================
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd.startsWith("CANTIDAD:")) {
      cantidadObjetivo = cmd.substring(9).toFloat();
      Serial.print("Cantidad establecida: ");
      Serial.println(cantidadObjetivo);
    }
    else if (cmd == "INICIAR") {
      bomba = true;
      digitalWrite(8, HIGH);
      tiempoInicio = millis();
      Serial.println("Bomba encendida");
    }
  }

  // Simulación: detener bomba después de 10 segundos
  if (bomba && (millis() - tiempoInicio > 10000)) {
    bomba = false;
    digitalWrite(8, LOW);
    Serial.println("Bomba apagada (simulación)");
  }

  delay(1000);
}
