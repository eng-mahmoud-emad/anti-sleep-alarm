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
- **More than 4 seconds closed:** the driver is drowsy.
- **About 8 seconds closed:** critical condition.

## Alerts and motor response

Python sends one of three commands over serial, and only when the state changes, so the link is not flooded with repeats:

- `R` - eyes open, normal driving
- `A` - drowsiness detected, slow down
- `S` - critical condition, stop

On drowsiness (more than 4 seconds closed):

- a continuous audio alarm sounds
- the eye landmarks change colour and a warning message is shown
- the motor starts slowing down

On the critical state (about 8 seconds closed):

- the motor speed ramps down through PWM until the motor stops completely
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
- L298N motor driver (or similar)
- DC motor for the vehicle model
- LED for the visual alert
- Serial link between the laptop and the Arduino

Software:

- Python with OpenCV and MediaPipe Face Mesh for eye detection
- Arduino sketch for PWM motor control
- Twilio API for the SMS alert

## Repo contents

- `README.md` - this overview.

## Code

**Pending.** The Python detection script and the Arduino sketch from the project are not in this repository yet. This README documents the system as it was built; the code will be added here once it is available.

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
