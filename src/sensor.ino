#include <DHT.h>

#define CROP_RICE 0
#define CROP_SOY 1

const int CROP_SELECTION = CROP_SOY; 

const int BTN_N_PIN       = 14; 
const int BTN_P_PIN       = 27; 
const int BTN_K_PIN       = 26; 
const int RAIN_BUTTON_PIN = 33;
const int LDR_PIN         = 35; 
const int DHT_PIN         = 4;  
const int RELAY_PIN       = 25; 
const int STATUS_LED_PIN  = 32;

#define DHTTYPE DHT22
DHT dht(DHT_PIN, DHTTYPE);

float moistureOnThreshold;
float moistureOffThreshold;
float phIdealLow;
float phIdealHigh;
const float phWarnLow   = 5.5;
const float phWarnHigh  = 7.5;

const unsigned long irrigationNormalDuration = 15000UL; 
const unsigned long irrigationShortDuration  = 5000UL;

bool relayState = false;
unsigned long relayTurnOnMillis = 0;
unsigned long currentIrrigationDuration;

float readPH_from_LDR() {
  int adc = analogRead(LDR_PIN);
  float ph = (adc / 4095.0) * 14.0;
  return ph;
}

bool isButtonPressed(int pin) {
  return digitalRead(pin) == LOW;
}

void setRelay(bool on) {
  relayState = on;
  digitalWrite(RELAY_PIN, on ? LOW : HIGH); 
}

void startIrrigation(unsigned long duration_ms) {
  
  if (isButtonPressed(RAIN_BUTTON_PIN)) {
      Serial.println("[BLOQUEIO] Irrigacao Suspensa: Previsao de Chuva Detectada.");
      return; 
  }

  String missing = "";
  if (isButtonPressed(BTN_N_PIN)) missing += "N "; 
  if (isButtonPressed(BTN_P_PIN)) missing += "P ";
  if (isButtonPressed(BTN_K_PIN)) missing += "K ";

  if (missing.length() > 0) {
    Serial.print("[BLOQUEIO] Irrigacao Suspensa: Nutrientes Faltando (");
    Serial.print(missing);
    Serial.println(").");
    return;
  }
  unsigned long now = millis();

  float humidity = dht.readHumidity();
  if (isnan(humidity)) {
    Serial.println("[ERRO] Falha ao ler DHT22. Irrigacao Bloqueada.");
    return;
  }

  currentIrrigationDuration = duration_ms;
  relayTurnOnMillis = now;
  setRelay(true);
  
  Serial.print("[ACAO] Irrigacao iniciada por ");
  Serial.print(duration_ms / 1000);
  Serial.println(" s (Condicoes Ideais)");
}

void setup() {
  Serial.begin(115200);
  delay(2000); 
  Serial.println("=== Sistema de Irrigacao Inteligente (Tudo em Um) ===");

  if (CROP_SELECTION == CROP_SOY) {
    moistureOnThreshold = 50.0;
    moistureOffThreshold = 65.0; 
    phIdealLow = 6.0;
    phIdealHigh = 6.8;
    Serial.println("Cultura Selecionada: SOJA (pH 6.0-6.8, Ligar < 50%)");
  } else {
    moistureOnThreshold = 70.0;
    moistureOffThreshold = 85.0; 
    phIdealLow = 5.5;
    phIdealHigh = 6.5;
    Serial.println("Cultura Selecionada: ARROZ (pH 5.5-6.5, Ligar < 70%)");
  }

  pinMode(BTN_N_PIN, INPUT_PULLUP);
  pinMode(BTN_P_PIN, INPUT_PULLUP);
  pinMode(BTN_K_PIN, INPUT_PULLUP);
  pinMode(RAIN_BUTTON_PIN, INPUT_PULLUP); 
  
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(STATUS_LED_PIN, OUTPUT); 
  
  setRelay(false); 
  digitalWrite(STATUS_LED_PIN, LOW); 

  dht.begin();
}

void loop() {
  static unsigned long lastSampleMillis = 0;
  unsigned long now = millis();

  if (now - lastSampleMillis >= 2000UL) {
    lastSampleMillis = now;

    float ph = readPH_from_LDR();
    float humidity = dht.readHumidity();
    
    bool n_is_missing = isButtonPressed(BTN_N_PIN);
    bool p_is_missing = isButtonPressed(BTN_P_PIN);
    bool k_is_missing = isButtonPressed(BTN_K_PIN);
    bool rain_is_forecasted = isButtonPressed(RAIN_BUTTON_PIN);

    if (isnan(humidity)) {
      Serial.println("[ERRO] Falha ao ler DHT22");
      humidity = 0.0;
    }

    Serial.print("N:"); Serial.print(n_is_missing ? "FALTA" : "OK"); Serial.print(" ");
    Serial.print("P:"); Serial.print(p_is_missing ? "FALTA" : "OK"); Serial.print(" ");
    Serial.print("K:"); Serial.print(k_is_missing ? "FALTA" : "OK"); Serial.print(" | ");
    Serial.print("pH:"); Serial.print(ph, 2); Serial.print(" | ");
    Serial.print("Umidade:"); Serial.print(humidity,1); Serial.print(" % | ");
    Serial.print("API Chuva:"); Serial.println(rain_is_forecasted ? "SIM (BLOQ)" : "NAO");
    
    bool is_ready_to_irrigate = !n_is_missing && !p_is_missing && !k_is_missing && !rain_is_forecasted && (humidity < moistureOnThreshold);
    digitalWrite(STATUS_LED_PIN, is_ready_to_irrigate ? HIGH : LOW);

    if (ph < phWarnLow || ph > phWarnHigh) {
      currentIrrigationDuration = irrigationShortDuration;
    } else {
      currentIrrigationDuration = irrigationNormalDuration;
    }

    if (!relayState) {
      if (humidity < moistureOnThreshold) {
        startIrrigation(currentIrrigationDuration);
      }
    } else {
      if (rain_is_forecasted || n_is_missing || p_is_missing || k_is_missing) {
          Serial.println("[ACAO] BLOQUEIO ATIVADO -> Desligando Irrigacao Imediatamente.");
          setRelay(false);
      }
      else if (humidity > moistureOffThreshold) {
        Serial.println("[ACAO] Umidade acima do limite de DESLIGAR (" + String(moistureOffThreshold) + "%) -> Desligando Irrigacao." );
        setRelay(false);
      }
      else if (now - relayTurnOnMillis >= currentIrrigationDuration) {
        Serial.println("[ACAO] Duracao de irrigacao (" + String(currentIrrigationDuration/1000.0) + "s) completada -> Desligando.");
        setRelay(false);
      }
    }

    if (ph < phIdealLow || ph > phIdealHigh) {
      Serial.print("[AVISO] pH fora da faixa ideal para a cultura. pH atual: ");
      Serial.println(ph,2);
    }

    Serial.println("---------------------------------------------");
  }

  delay(10);
}