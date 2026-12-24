int IN1 = 4;
int IN2 = 5;
int IN3 = 8;
int IN4 = 7;

int ENA = 3;
int ENB = 6;

int LED_PIN = 10;   // 🔥 LED هنا

int speedNormal = 255;
int currentSpeed = 0;

String cmd = "";

bool started = false;
bool accelerating = false;
bool slowing = false;

// 🔥 LED states
bool ledBlink = false;
bool ledOn = false;

unsigned long lastStepTime = 0;
unsigned long lastBlinkTime = 0;

// 🔥 Tuned values
int accelStep = 8;
int brakeStep = 5;

int accelDelay = 40;
int brakeDelay = 80;

// 🔥 سرعة البلينك
int blinkInterval = 100;   // سريع شوية

void setup() {
  Serial.begin(9600);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);

  pinMode(LED_PIN, OUTPUT);

  stopMotor();
  digitalWrite(LED_PIN, LOW);

  Serial.println("READY");
}

void loop() {

  // ===== SERIAL COMMANDS =====
  if (Serial.available()) {

    cmd = Serial.readStringUntil('\n');
    cmd.trim();

    Serial.print("Received: ");
    Serial.println(cmd);

    // FIRST START
    if (!started) {
      if (cmd == "R") {
        started = true;
        accelerating = true;

        ledBlink = false;
        ledOn = false;   // 🔥 OFF

        Serial.println("🟢 STARTING (gradual)");
      } else {
        stopMotor();
      }
      return;
    }

    // NORMAL COMMANDS
    if (cmd == "R") {
      Serial.println("🚗 ACCELERATE");

      slowing = false;
      accelerating = true;

      ledBlink = false;
      ledOn = false;   // 🔥 OFF
    }

    else if (cmd == "A") {
      Serial.println("⚠️ SLOW DOWN");

      accelerating = false;
      slowing = true;

      ledBlink = true;   // 🔥 BLINK
      ledOn = false;
    }

    else if (cmd == "S") {
      Serial.println("🛑 STOP");

      accelerating = false;
      slowing = false;
      stopMotor();

      ledBlink = false;
      ledOn = true;   // 🔥 ON ثابت
    }
  }

  // ===== LED CONTROL =====
  if (ledBlink) {
    if (millis() - lastBlinkTime >= blinkInterval) {
      digitalWrite(LED_PIN, !digitalRead(LED_PIN));
      lastBlinkTime = millis();
    }
  }
  else {
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
  }

  // ===== GRADUAL ACCELERATION =====
  if (accelerating && currentSpeed < speedNormal) {

    if (millis() - lastStepTime >= accelDelay) {

      currentSpeed += accelStep;
      if (currentSpeed > speedNormal) currentSpeed = speedNormal;

      digitalWrite(IN1, HIGH);
      digitalWrite(IN2, LOW);
      digitalWrite(IN3, HIGH);
      digitalWrite(IN4, LOW);

      analogWrite(ENA, currentSpeed);
      analogWrite(ENB, currentSpeed);

      lastStepTime = millis();

      if (currentSpeed == speedNormal) {
        accelerating = false;
        Serial.println("✅ FULL SPEED REACHED");
      }
    }
  }

  // ===== GRADUAL SLOW =====
  if (slowing && currentSpeed > 0) {

    if (millis() - lastStepTime >= brakeDelay) {

      currentSpeed -= brakeStep;

      if (currentSpeed < 60) {
        currentSpeed = 60;
      }

      analogWrite(ENA, currentSpeed);
      analogWrite(ENB, currentSpeed);

      lastStepTime = millis();
    }
  }
}

// ================= MOTOR FUNCTIONS =================

void stopMotor() {

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);

  analogWrite(ENA, 0);
  analogWrite(ENB, 0);

  currentSpeed = 0;
}