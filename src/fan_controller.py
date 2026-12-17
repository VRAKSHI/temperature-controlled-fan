"""Temperature-controlled DC fan using an LM35 and MCP3008."""

import argparse
import math
import os
import time
from dataclasses import dataclass

ADC_CHANNEL = 0
FAN_PIN = 18
VREF = 3.3
ADC_MAX = 1023
SAMPLE_COUNT = 5
SAMPLE_INTERVAL = 0.1
LOOP_INTERVAL = 1.0
START_TEMP_C = 30.0
STOP_TEMP_C = 28.0
FULL_SPEED_TEMP_C = 45.0
MIN_DUTY = 0.35


@dataclass(frozen=True)
class ControllerConfig:
    adc_channel: int = ADC_CHANNEL
    fan_pin: int = FAN_PIN
    vref: float = VREF
    sample_count: int = SAMPLE_COUNT
    sample_interval: float = SAMPLE_INTERVAL
    loop_interval: float = LOOP_INTERVAL
    start_temp_c: float = START_TEMP_C
    stop_temp_c: float = STOP_TEMP_C
    full_speed_temp_c: float = FULL_SPEED_TEMP_C
    min_duty: float = MIN_DUTY

    def validate(self):
        if not 0 <= self.adc_channel <= 7:
            raise ValueError("adc_channel must be between 0 and 7")
        if not 0 <= self.fan_pin <= 27:
            raise ValueError("fan_pin must be a valid BCM GPIO number")
        if self.vref <= 0:
            raise ValueError("vref must be positive")
        if self.sample_count < 1:
            raise ValueError("sample_count must be at least 1")
        if self.sample_interval < 0 or self.loop_interval < 0:
            raise ValueError("timing intervals cannot be negative")
        if self.stop_temp_c >= self.start_temp_c:
            raise ValueError("stop_temp_c must be lower than start_temp_c")
        if self.full_speed_temp_c <= self.start_temp_c:
            raise ValueError("full_speed_temp_c must be higher than start_temp_c")
        if not 0.0 < self.min_duty <= 1.0:
            raise ValueError("min_duty must be greater than 0 and at most 1")


def read_adc(spi, channel):
    """Read one 10-bit MCP3008 channel."""
    if not 0 <= channel <= 7:
        raise ValueError("MCP3008 channel must be between 0 and 7")
    response = spi.xfer2([1, (8 + channel) << 4, 0])
    return ((response[1] & 3) << 8) | response[2]


def adc_to_temperature(adc_value, vref=VREF):
    """Convert the LM35's nominal 10 mV/°C output to Celsius."""
    if not 0 <= adc_value <= ADC_MAX:
        raise ValueError("ADC reading must be between 0 and 1023")
    if not math.isfinite(vref) or vref <= 0:
        raise ValueError("ADC reference voltage must be positive")
    voltage = adc_value * vref / ADC_MAX
    return voltage * 100.0


def fan_state_and_duty(
    temperature_c,
    fan_on,
    start_temp=START_TEMP_C,
    stop_temp=STOP_TEMP_C,
    full_speed_temp=FULL_SPEED_TEMP_C,
    min_duty=MIN_DUTY,
):
    """Apply hysteresis and return the updated fan state and PWM duty."""
    if not math.isfinite(temperature_c):
        raise ValueError("temperature_c must be finite")
    if stop_temp >= start_temp:
        raise ValueError("stop_temp must be lower than start_temp")
    if full_speed_temp <= start_temp:
        raise ValueError("full_speed_temp must be higher than start_temp")
    if not 0.0 < min_duty <= 1.0:
        raise ValueError("min_duty must be greater than 0 and at most 1")

    if fan_on:
        fan_on = temperature_c > stop_temp
    else:
        fan_on = temperature_c >= start_temp

    if not fan_on:
        return False, 0.0

    fraction = (temperature_c - start_temp) / (full_speed_temp - start_temp)
    duty = min(1.0, max(min_duty, fraction))
    return True, duty


def read_temperature(spi, channel=ADC_CHANNEL, vref=VREF,
                    sample_count=SAMPLE_COUNT,
                    sample_interval=SAMPLE_INTERVAL):
    """Average ADC samples and convert the result to Celsius."""
    readings = []
    for _ in range(sample_count):
        readings.append(read_adc(spi, channel))
        if sample_interval > 0:
            time.sleep(sample_interval)
    return adc_to_temperature(sum(readings) / len(readings), vref)

def environment_config():
    """Build a controller configuration from environment overrides."""
    config = ControllerConfig(
        adc_channel=int(os.getenv("FAN_ADC_CHANNEL", ADC_CHANNEL)),
        fan_pin=int(os.getenv("FAN_GPIO_PIN", FAN_PIN)),
        vref=float(os.getenv("FAN_VREF", VREF)),
        sample_count=int(os.getenv("FAN_SAMPLE_COUNT", SAMPLE_COUNT)),
        sample_interval=float(os.getenv("FAN_SAMPLE_INTERVAL", SAMPLE_INTERVAL)),
        loop_interval=float(os.getenv("FAN_LOOP_INTERVAL", LOOP_INTERVAL)),
        start_temp_c=float(os.getenv("FAN_START_TEMP_C", START_TEMP_C)),
        stop_temp_c=float(os.getenv("FAN_STOP_TEMP_C", STOP_TEMP_C)),
        full_speed_temp_c=float(os.getenv("FAN_FULL_SPEED_TEMP_C", FULL_SPEED_TEMP_C)),
        min_duty=float(os.getenv("FAN_MIN_DUTY", MIN_DUTY)),
    )
    config.validate()
    return config

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Control a PWM fan from an LM35 through an MCP3008."
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="use simulated ADC and GPIO devices")
    parser.add_argument("--once", action="store_true",
                        help="sample and update once, then exit")
    parser.add_argument("--start-temp", type=float,
                        help="temperature at which the fan starts")
    parser.add_argument("--stop-temp", type=float,
                        help="temperature at which the fan stops")
    parser.add_argument("--full-speed-temp", type=float,
                        help="temperature at which PWM reaches 100 percent")
    parser.add_argument("--channel", type=int, choices=range(8),
                        help="MCP3008 channel")
    parser.add_argument("--pin", type=int,
                        help="BCM fan PWM output GPIO")
    return parser

def main(argv=None):
    args = parse_args(argv).parse_args(argv)
    config = environment_config()

    overrides = {
        "adc_channel": args.channel,
        "fan_pin": args.pin,
        "start_temp_c": args.start_temp,
        "stop_temp_c": args.stop_temp,
        "full_speed_temp_c": args.full_speed_temp,
    }
    values = {name: value for name, value in overrides.items()
              if value is not None}
    if values:
        config = ControllerConfig(
            **{**config.__dict__, **values}
        )
    config.validate()

    if args.dry_run:
        run_dry(config, args.once)
        return

    import spidev
    from gpiozero import PWMOutputDevice

    spi = spidev.SpiDev()
    fan = PWMOutputDevice(config.fan_pin, initial_value=0)
    fan_on = False

    try:
        spi.open(0, 0)
        spi.max_speed_hz = 1_350_000
        print("Fan controller running; press Ctrl+C to stop.")

        while True:
            temperature_c = read_temperature(
                spi, config.adc_channel, config.vref,
                config.sample_count, config.sample_interval
            )
            fan_on, duty = fan_state_and_duty(
                temperature_c, fan_on,
                config.start_temp_c, config.stop_temp_c,
                config.full_speed_temp_c, config.min_duty
            )
            fan.value = duty
            print(
                "Temperature: {:.1f} °C | Fan: {} | PWM: {:.0f}%".format(
                    temperature_c,
                    "ON" if fan_on else "OFF",
                    duty * 100,
                )
            )
            if args.once:
                break
            time.sleep(config.loop_interval)
    except KeyboardInterrupt:
        print("\nStopping fan controller.")
    finally:
        fan.off()
        fan.close()
        spi.close()

def run_dry(config, once=False):
    fan_on = False
    temperature_c = config.stop_temp_c - 1.0
    print("Dry-run mode: no GPIO or SPI hardware will be accessed.")
    while True:
        fan_on, duty = fan_state_and_duty(
            temperature_c, fan_on,
            config.start_temp_c, config.stop_temp_c,
            config.full_speed_temp_c, config.min_duty
        )
        print(
            "Temperature: {:.1f} °C | Fan: {} | PWM: {:.0f}%".format(
                temperature_c, "ON" if fan_on else "OFF", duty * 100
            )
        )
        if once:
            break
        temperature_c += 1.0
        if temperature_c > config.full_speed_temp_c + 5:
            temperature_c = config.stop_temp_c - 1.0
        time.sleep(config.loop_interval)


if __name__ == "__main__":
    main()
