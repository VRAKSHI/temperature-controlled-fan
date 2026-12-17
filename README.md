# Temperature-Controlled Fan

![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Platform](https://img.shields.io/badge/platform-Raspberry%20Pi%205-red.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

A Raspberry Pi 5 temperature-controlled DC fan using an LM35 analog temperature sensor, an MCP3008 10-bit SPI ADC, hysteresis, and GPIO PWM control.

## Highlights

- LM35 temperature conversion: `T(°C) = (ADC × VREF / 1023) / 0.010`
- MCP3008 channel selection and averaged ADC samples
- Configurable hysteresis thresholds
- PWM duty scaling from a minimum duty to 100%
- Hardware-independent controller tests
- Dry-run mode for Pi-independent verification
- Original embedded-systems report and wiring documentation

## Repository map

| Path | Purpose |
|---|---|
| [`src/fan_controller.py`](src/fan_controller.py) | ADC conversion, hysteresis, PWM, CLI, and hardware entry point |
| [`tests/test_control.py`](tests/test_control.py) | Hardware-independent unit tests |
| [`docs/`](docs/) | Architecture and hardware/wiring notes |
| [`report/`](report/) | Original project presentation/report |
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Automated build and test workflow |

## Hardware

- Raspberry Pi with SPI enabled
- LM35 temperature sensor
- MCP3008 ADC
- DC fan and a suitable logic-level MOSFET or transistor driver
- Separate fan power supply, as required by the fan

### Wiring

| MCP3008 | Raspberry Pi |
| --- | --- |
| VDD, VREF | 3.3 V |
| AGND, DGND | GND |
| CLK | GPIO11 / SCLK |
| DOUT | GPIO9 / MISO |
| DIN | GPIO10 / MOSI |
| CS/SHDN | GPIO8 / CE0 |

| Signal | Connection |
| --- | --- |
| LM35 output | MCP3008 CH0 |
| LM35 supply and ground | Suitable supply and common ground; verify the sensor's datasheet and pinout |
| Fan driver control | GPIO18 |
| Fan power | Separate supply through the driver |

**Electrical safety:** Do not connect a fan directly to a Raspberry Pi GPIO.
Use a properly rated driver and fan supply, and connect the Pi and fan-supply
grounds together. Fit a flyback diode when required by the fan/driver (for
example, with a brushed DC motor). The MCP3008 inputs must stay between ground
and VREF (3.3 V in this wiring); check the LM35 output over the full expected
temperature range and add appropriate signal conditioning if it could exceed
that limit. This example PWM-switches a DC fan's power through a driver; it is
not a 4-wire PC fan PWM-input circuit.

Enable SPI with `sudo raspi-config` (Interface Options → SPI), then reboot if prompted.

## Install

On the Raspberry Pi:

```bash
sudo apt update
sudo apt install -y python3-venv
python3 -m venv .venv --system-site-packages
source .venv/bin/activate
pip install -r requirements.txt
```

`gpiozero` uses the available GPIO pin factory. If the default backend is not
available on your Raspberry Pi OS installation, install and configure a
supported backend such as `pigpio` or `lgpio`.

## Run

```bash
python src/fan_controller.py
```

Hardware-independent demo:

```bash
python src/fan_controller.py --dry-run --once
python src/fan_controller.py --dry-run
```

Defaults in `src/fan_controller.py`:

- ADC channel: `0`
- Fan control pin: BCM `18`
- Start fan at: `30 °C`
- Stop fan at: `28 °C`
- Reach full duty at: `45 °C`
- Sensor reference voltage: `3.3 V`

The defaults in `src/fan_controller.py` use 30 °C to start and 28 °C to stop.
The original project report discusses a 27 °C threshold-based experiment,
so use the CLI or environment variables to match the hardware configuration
you physically tested.

Supported overrides:

```text
--channel 0
--pin 18
--start-temp 27
--stop-temp 27
--full-speed-temp 45
--dry-run
--once
```

Environment variables include `FAN_ADC_CHANNEL`, `FAN_GPIO_PIN`, `FAN_VREF`,
`FAN_SAMPLE_COUNT`, `FAN_LOOP_INTERVAL`, `FAN_START_TEMP_C`,
`FAN_STOP_TEMP_C`, `FAN_FULL_SPEED_TEMP_C`, and `FAN_MIN_DUTY`.

## Test

The unit tests do not require Raspberry Pi hardware:

```bash
python -m unittest discover -s tests -v
```

Or use the Makefile:

```bash
make test
make dry-run
```

## Safety and calibration

- Never connect a fan directly to a GPIO pin.
- Use a flyback diode for an inductive brushed DC motor where appropriate.
- Supply a fan from a separate supply rated for its voltage and inrush current.
- Verify that LM35, MCP3008, and Raspberry Pi grounds are common.
- Calibrate with a trusted thermometer and account for LM35 self-heating.
- The MCP3008 analog input must remain within `0 V` to `VREF`.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Hardware and wiring](docs/HARDWARE.md)
- [Usage and calibration](docs/USAGE.md)
- [Original project report](report/EMBEDDED_SYSTEMS.pdf)

## Troubleshooting

- **SPI device error:** Enable SPI and verify the MCP3008 wiring, especially
  CE0, MOSI, MISO, and SCLK.
- **Unexpected temperature:** Check LM35 pinout, shared ground, VREF, and the
  sensor's datasheet. Keep the ADC input within its allowed range.
- **Fan does not start:** Verify the driver circuit and fan supply. Some fans
  need a minimum starting duty cycle; adjust `MIN_DUTY` if appropriate.
- **GPIO backend error:** Install/configure a GPIO Zero-compatible pin factory.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
