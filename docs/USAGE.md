# Usage and Calibration

## Hardware-independent dry run

```bash
python src/fan_controller.py --dry-run --once
make dry-run
```

## Hardware run

Enable SPI and install dependencies:

```bash
sudo apt update
sudo apt install -y python3-venv
python3 -m venv .venv --system-site-packages
source .venv/bin/activate
pip install -r requirements.txt
python src/fan_controller.py
```

## CLI overrides

```bash
python src/fan_controller.py \
  --channel 0 \
  --pin 18 \
  --start-temp 27 \
  --stop-temp 26 \
  --full-speed-temp 45
```

## Calibration

1. Measure actual VREF with the Pi hardware.
2. Compare LM35 readings against a calibrated thermometer.
3. Add a sensor offset if required.
4. Confirm the ADC channel and SPI CE0 wiring.
5. Test the minimum PWM duty needed to start the fan.
6. Verify hysteresis spacing avoids frequent switching.

The project report presents a 27 °C threshold-based control description.
The source retains a 30 °C start and 28 °C stop default so hysteresis is
explicit; configure matching values for the final hardware demonstration.
