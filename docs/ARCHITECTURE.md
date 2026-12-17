# Architecture

## Data flow

```text
LM35 -> MCP3008 ADC -> SPI sample -> averaged voltage -> Celsius -> hysteresis -> PWM duty
```

## Pure control logic

`adc_to_temperature()` and `fan_state_and_duty()` contain hardware-independent calculations and validation.

## Hardware adapter

`main()` opens `spidev` and `gpiozero`, samples the MCP3008 channel, updates the PWM output, and shuts the fan off during cleanup.

## State machine

- OFF: start at or above `start_temp_c`
- ON: remain on above `stop_temp_c`
- OFF: stop at or below `stop_temp_c`
- Duty: scale from `start_temp_c` to `full_speed_temp_c`, with `min_duty` as the lower bound

## Failure behavior

- Invalid configuration raises a clear `ValueError`.
- Keyboard interrupt stops and closes the hardware resources.
- Dry-run mode never imports or opens SPI/GPIO hardware.
