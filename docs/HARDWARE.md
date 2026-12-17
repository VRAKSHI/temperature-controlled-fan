# Hardware and Wiring

## Components

- Raspberry Pi 5
- LM35 temperature sensor
- MCP3008 10-bit ADC
- Suitable logic-level MOSFET or transistor fan driver
- Flyback/protection components as required
- 5 V or fan-rated supply
- Brushed DC fan

## MCP3008 to Raspberry Pi

| MCP3008 | Raspberry Pi |
|---|---|
| VDD | 3.3 V |
| VREF | 3.3 V |
| AGND | GND |
| DGND | GND |
| CLK | GPIO11/SCLK |
| DOUT | GPIO9/MISO |
| DIN | GPIO10/MOSI |
| CS/SHDN | GPIO8/CE0 |

Connect LM35 output to MCP3008 channel 0 and common grounds together.
The repository assumes a nominal LM35 transfer of 10 mV/°C.

## Fan driver

Do not connect the fan directly to Raspberry Pi GPIO. Use a fan driver,
with a separate supply if the fan requires more than GPIO voltage or current.
Install the diode or motor-protection circuit required by the selected fan and
transistor/MOSFET.

## PWM

The reference GPIO is BCM 18. Verify BCM pin numbering and avoid board revision
conflicts. A 4-wire PWM fan may require a separate fan-PWM input circuit rather
than power switching.
