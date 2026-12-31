# Bench check: does 3.3 V switch the alarm trigger?

No printed part and no boat needed.

![left, the bench hookup; right, the transistor that replaces the module if it fails](out/bench-check.png)

Drawing: [`bench-check.drawio`](bench-check.drawio)

**On the bench:** the XY-MOS module, the buzzer on hand, a 1N4148 diode, a 2-pin header, a meter, 12 V, and an adjustable low-voltage supply.

## Steps

1. Solder the header to J1. **Power off**, find its ground: the J1 pin that beeps to VIN− on the meter. If neither pin beeps, stop; the drawing is wrong about this board.
2. Buzzer straight across 12 V, with the meter in series on mA. Note the current, and how loud full tone is.
3. Hook up the left-hand drawing. Set supply 2 to **3.3 V** before connecting it.
4. Listen, then read the volts from OUT+ to OUT−. Then put the meter in series with the J1 signal wire and read the mA going in.
5. Turn supply 2 down to **2.5 V**. Listen and read again.
6. Disconnect the J1 signal wire. The buzzer must go silent.

| | Tone: full, weak or none | OUT+ to OUT− | Current |
|---|---|---|---|
| Straight across 12 V | | | buzzer: ____ mA |
| 3.3 V on J1 | | ____ V | into J1: ____ mA |
| 2.5 V on J1 | | ____ V | |
| J1 signal off | | ____ V | |

A pass is full tone with 11.8 V or more across the buzzer.
More than about 10 mA into J1 is a fail even with full tone: a bench supply gives whatever the module asks for, and GPIO 32 may not. The 10 mA is a cautious guess, not an ESP32 datasheet limit.

## What the result means

| 3.3 V | 2.5 V | Then |
|---|---|---|
| pass | pass | Keep the module. |
| pass | fail | It works on the bench, with too little to spare for the boat's ground offset. Use the transistor. |
| fail | either | Use the transistor. |

2.5 V is 3.3 V less the 0.8 V of ground offset allowed for in the [README](README.md#margin).
If the buzzer stays on in step 6, the module needs a resistor from J1 signal to J1 ground before it is used.

## The transistor

Calculated, not yet built. One transistor and two resistors take the module's place; the single wire from the HALMET and its firmware stay as they are.

| | Value | From |
|---|---|---|
| Buzzer current it can switch with 2.5 V in | 36 mA, worst case | base current 0.6 mA x gain 60 |
| Load on GPIO 32 | about 2.5 mA | (3.3 − 0.8 V) / 1 kΩ |
| Input that starts to turn it on | about 1.2 V | 0.6 V at the base, halved by R1 and R2 |

Gain (60 at 50 mA, minimum) and base voltage (0.95 V at 50 mA, maximum) are from the [onsemi datasheet](https://www.onsemi.com/pdf/datasheet/2n3903-d.pdf).
If step 2 reads more than 36 mA, the resistors need working out again.

It turns on at a lower voltage than the module's FETs (1.7 V at least). That is why it tolerates more lost voltage, and it has a cost: HALMET ground sitting 1.2 V **above** the pod's would sound the alarm by itself.
R2 is there to keep that figure from being 0.6 V. On the boat, note which ground is higher, not only by how much.
