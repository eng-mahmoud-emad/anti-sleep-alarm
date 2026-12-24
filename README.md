# Anti-Sleep Camera-Based Alarm System

A camera-based driver drowsiness detector with a real-time alert and an automatic slowdown.

## The problem

Driver drowsiness is one of the leading causes of road accidents. This project builds a real-time system that watches the driver's eyes with a camera, detects prolonged eye closure, and reacts: it raises an alarm, slows the vehicle down, and sends an SMS alert.

## How it works

The system is split into two modules that talk to each other over a serial connection:

- **Vision module (Python on a laptop):** the laptop camera captures the driver's face, and MediaPipe Face Mesh tracks 468 facial landmarks in real time, including the points around both eyes.
- **Control module (Arduino):** drives the motor of a small Arduino car model through an L298N motor driver, using PWM for speed control.

The car model stands in for a real vehicle: when the driver becomes drowsy the car slows down, and if the eyes stay closed it comes to a stop.

## Detection logic

The eye state comes from the Eye Aspect Ratio (EAR), computed from the distances between the eye landmarks:

*EAR = vertical distances / horizontal distances*

When the eye closes, the vertical distances shrink while the horizontal distance stays almost the same, so the ratio drops. An EAR below 0.18 is treated as a closed eye.

Time is what separates a normal blink from drowsiness:

- **Short closure:** a blink, ignored.
- **More than 4 seconds closed:** the driver is drowsy. The alarm starts and the car begins to slow.
- **About 8 seconds closed:** the critical state. The motor ramps down to a stop and the SMS alert goes out.

## Alerts and motor response

Python sends one of three commands over serial, and only when the state changes, so the link is not flooded with repeats:

- `R` - eyes open, normal driving
- `A` - drowsiness detected, slow down
- `S` - critical condition, stop

On drowsiness:

- a continuous audio alarm sounds
- the eye landmarks change colour and a warning message is shown
- the motor starts slowing down, and the LED blinks

On the critical state (about 8 seconds closed):

- the motor speed ramps down through PWM until the motor stops completely, and the LED stays on
- an SMS alert is sent through the Twilio API

Motor control is deliberately gradual: speed steps up smoothly on acceleration and steps down smoothly on deceleration instead of changing abruptly, and a minimum speed is held during the slowdown to avoid a sudden stop. If the critical state continues, a dedicated stop function halts the motor fully.

## Recovery

When the driver's eyes reopen:

- the timer resets
- the alarm stops
- an `R` (resume) command is sent
- the motor accelerates gradually back to normal speed

## Hardware and software

Hardware:

- Laptop with a camera
- Arduino microcontroller
- L298N motor driver
- Two DC motors for the vehicle model
- LED for the visual alert
- Serial link between the laptop and the Arduino

Software:

- Python with OpenCV and MediaPipe Face Mesh for eye detection
- Arduino sketch for PWM motor control
- Twilio API for the SMS alert

## Code

This is the team's own code from the project:

- `code/project_no_buzzer.py` - the Python side: camera capture, Face Mesh, the Eye Aspect Ratio, the timers, the alarm, the on-screen warning and the serial commands.
- `PROJECT_WORKING/PROJECT_WORKING.ino` - the Arduino side: reads the serial commands, drives the two motors through the L298N with gradual acceleration and deceleration, and controls the LED. The folder name has to match the sketch name for the Arduino IDE.
- `requirements.txt`, `.env.example`, `.gitignore` - setup files.

The Twilio credentials and phone numbers that were hardcoded in the original script are not in this repository. They are read from four environment variables instead; `.env.example` lists them.

One change was made to the Python script: it now sends a newline after each command, because the sketch reads each command up to a newline character. Without it, every command sat in the buffer until the read timed out, so the Arduino acted up to a second late. Nothing else about the behaviour was changed.

This code has not been run or tested here, and no result in this README was measured by us. The README itself was written from the project report.

### Wiring

The pins come from the sketch's own definitions:

| Arduino pin | Connects to |
| --- | --- |
| D4 | L298N IN1 |
| D5 | L298N IN2 |
| D8 | L298N IN3 |
| D7 | L298N IN4 |
| D3 (PWM) | L298N ENA |
| D6 (PWM) | L298N ENB |
| D10 | LED (with its series resistor) |

- L298N OUT1/OUT2 drive one DC motor, OUT3/OUT4 the other.
- The Arduino and the L298N share a common ground.
- The Arduino talks to the laptop over USB at 9600 baud, which is what the sketch and the script both use.

### How to run it

1. Install the Python dependencies: `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in the four values: Twilio account SID, auth token, the Twilio number to send from, and the emergency number to alert.
3. Put the alarm sound file `alarme.mp3` next to the script, in `code/`. It is not in this repository - supply your own.
4. Check the serial port. The script opens `COM9`; change it in `init_serial("COM9")` to the port your Arduino appears on.
5. Upload `PROJECT_WORKING/PROJECT_WORKING.ino` with the Arduino IDE first. The sketch prints `READY` on the serial line when it starts.
6. Run the script: `python -m dotenv run -- python code/project_no_buzzer.py`

## Repo contents

- `code/project_no_buzzer.py` - the Python detection script.
- `PROJECT_WORKING/PROJECT_WORKING.ino` - the Arduino sketch.
- `requirements.txt` - the Python packages the script imports.
- `.env.example` - the four environment variables, with empty values.
- `.gitignore` - keeps `.env` out of the repository.
- `README.md` - this overview.

## Results

As reported from testing under different conditions, the system:

- detected prolonged eye closure
- told blinking apart from drowsiness
- triggered the alerts immediately on detection
- reduced motor speed gradually while the drowsiness persisted
- simulated the SMS alert transmission
- restored motor operation when alertness returned

Response time and accuracy were acceptable for a prototype.

## Limitations

- Performance depends on lighting conditions.
- Camera accuracy can be affected by head movement or occlusion.
- The SMS feature is simulated, and could be improved with a real GSM module.

## Future work

- Deep learning to improve detection accuracy and reduce false alarms
- More fatigue indicators: head movement, yawning and blink rate
- Infrared cameras and automotive-grade hardware instead of a laptop-based setup
- A direct connection to the vehicle's ECU or CAN bus, for safer speed control and automatic braking
- GPS-based emergency alerts
- Steering wheel or seat vibration warnings
- Extensive testing in real driving conditions

## Team

A five-person student project: Faculty of Engineering, Level 3, Electronics & Communications Department, Sphinx University.

Supervised by Dr. Ashraf M. Abdelhamid.

Authors:

- Ahmed Samir Yahia
- Mohamed Youssef Ali
- Sarah Mohamed Shaban
- Mahmoud Emad Mohamed
- Mohamed Mohamed Farouk

## References

[1] B. O. Dinçer, A. Sevim, and A. Eleyan, "Image Processing Based Anti-Sleep Alarm System for Drowsy Drivers," in Proceedings of the Fifth International Conference on Technological Advances in Electrical, Electronics and Computer Engineering (TAEECE), Turkey, 2018.

[2] C. Fors et al., Camera-Based Sleepiness Detection: Final Report of the Project SleepEYE. Virtual Prototyping and Assessment by Simulation, 2011.

[3] S. M. Kapse, S. K. Kapse, and P. S. Kshirsagar, "Anti Sleep Detection System," International Journal of Advance Research and Innovative Ideas in Education (IJARIIE), vol. 10, no. 2, 2024.
