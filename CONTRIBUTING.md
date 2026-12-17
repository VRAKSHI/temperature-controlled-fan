# Contributing

Contributions should improve reproducibility, safety, or hardware-independent test coverage.

## Development

```bash
python -m unittest discover -s tests -v
python src/fan_controller.py --dry-run --once
```

## Pull requests

- Keep hardware and pure-control logic separated.
- Add tests for ADC, hysteresis, or PWM changes.
- Document GPIO, voltage, driver, fan, and sensor assumptions.
- Do not commit credentials or private hardware data.
