# Atari Autofire PCB

> A compact NE555-based autofire modification that fits inside a standard **Atari CX-40** (and compatible) 9-pin joystick shell — no external hardware, no battery, adjustable speed, clean on/off switch.

<p align="center">
  <img src="docs/images/concept.svg" alt="Concept diagram — PCB installed inside Atari joystick" width="700"/>
</p>

---

## Overview

The mod intercepts the **Fire** button line (DB9 pin 6) and replaces single button-presses with a rapid oscillating signal driven by a **NE555 timer** in astable mode. The autofire rate is continuously adjustable from **~4 Hz** (leisurely) to **~30 Hz** (maximum), and the circuit can be completely disabled — passing the original button signal through unmodified — via a small slide switch accessible from the outside of the shell.

Power is drawn directly from the joystick port (+5 V, pin 5/7), so no battery or external supply is needed.

| Property | Value |
|---|---|
| Board size | 28 × 18 mm |
| Layers | 2 (FR4, 1.6 mm) |
| Supply voltage | 5 V (from joystick port) |
| Autofire range | ~4 – 30 Hz |
| Current draw | < 5 mA |
| Fits | Atari CX-40, CX-22, most DB9 joystick clones |
| License | CERN-OHL-P v2 (open hardware) |

---

## How It Works

<p align="center">
  <img src="docs/images/schematic.svg" alt="Schematic — NE555 astable autofire circuit" width="780"/>
</p>

The **NE555** (or low-power CMOS **LMC555**) runs in classic astable configuration:

```
f  =  1.44 / ((R1 + 2 × RV1) × C1)
```

With the component values in this design:

- **R1** = 1 kΩ (minimum discharge resistance — prevents duty-cycle runaway)
- **RV1** = 0 – 10 kΩ trimmer pot (speed control)
- **C1** = 10 µF electrolytic

This gives a frequency range of approximately **4 Hz to 30 Hz** and a duty cycle close to 50% across most of the range.

The 555 output drives the base of **Q1** (2N3904 NPN) through current-limiting resistor **R2**. Q1 acts as an open-collector switch: when the 555 output goes HIGH, Q1 saturates and pulls the fire output line (DB9 pin 9, wired back to the computer) to GND — exactly as a real button press would.

**SW1** ties the 555's RST pin (pin 4) either to VCC (oscillator runs) or GND (oscillator halted, Q1 off). In the halted state the original fire button signal passes through **D1** and the pull-up **R4** to the output line unchanged, so the joystick functions normally.

---

## PCB

### Top copper (component side)

<p align="center">
  <img src="docs/images/pcb_top.svg" alt="PCB top copper layer" width="560"/>
</p>

### Bottom copper (GND plane)

<p align="center">
  <img src="docs/images/pcb_bottom.svg" alt="PCB bottom copper — solid GND plane" width="560"/>
</p>

The bottom layer is a solid **GND copper pour** with clearance openings around non-GND through-hole pads. This simplifies routing, improves noise immunity, and gives the 555 a low-impedance ground reference.

---

## Bill of Materials

| Ref | Value | Package | Notes |
|---|---|---|---|
| U1 | NE555P / **LMC555CN** | DIP-8 | CMOS LMC555 preferred — lower quiescent current |
| Q1 | 2N3904 | TO-92 | Any general-purpose NPN; flat face matches silkscreen |
| D1 | 1N4148 | DO-35 | Cathode band toward J1 connector |
| RV1 | 10 kΩ trimmer | Bourns 3296W | Horizontal adjust; shaft accessible through shell hole |
| R1 | 1 kΩ | Axial ¼ W | |
| R2 | 10 kΩ | Axial ¼ W | |
| R3 | 470 Ω | Axial ¼ W | |
| R4 | 10 kΩ | Axial ¼ W | |
| C1 | 10 µF / 16 V | Electrolytic Ø5 mm | Observe polarity — (+) toward pin 1 of J1 |
| C2 | 100 nF | Ceramic 2 mm pitch | VCC decoupling — place close to U1 |
| SW1 | SPDT slide | SS12D00G3 (2 mm) | On/Off enable |
| LED1 | 3 mm red | Through-hole | Optional; blinks at autofire rate |
| J1 | 9-pin SIL header | 2.54 mm | Wire to DE-9 female socket on cable |

Full BOM with suggested Mouser / LCSC part numbers: [`hardware/BOM.csv`](hardware/BOM.csv)

---

## DB9 Pinout (Atari / Commodore standard)

```
Pin  Signal    Direction    Notes
───  ────────  ───────────  ─────────────────────────────────────
 1   UP        Input        Joystick up (passes through unmodified)
 2   DOWN      Input        Joystick down
 3   LEFT      Input        Joystick left
 4   RIGHT     Input        Joystick right
 5   +5 V      Power in     VCC for PCB
 6   FIRE IN   Input        From joystick fire button → PCB
 7   +5 V      Power in     Alternate VCC (some ports)
 8   GND       Ground       Common ground
 9   FIRE OUT  Output       PCB output → computer fire pin
```

> **Note:** Pins 1–4 are not routed through the PCB — they connect directly from the joystick to the cable, so all directions work regardless of switch state.

---

## Ordering the PCB

Upload **[`hardware/AtariAutofire-Gerbers.zip`](hardware/AtariAutofire-Gerbers.zip)** directly to any PCB fab:

| Fab | URL | Notes |
|---|---|---|
| JLCPCB | jlcpcb.com | Cheapest for 5 pcs; confirm 28×18 mm |
| PCBWay | pcbway.com | Good quality; more finish options |
| OSH Park | oshpark.com | USA; purple PCBs; per-3 pricing |
| Aisler | aisler.net | EU; ships from Germany |

**Recommended fab settings:**

```
Board size:     28 × 18 mm
Layers:         2
Thickness:      1.6 mm
Copper weight:  1 oz
Surface finish: HASL (cheapest) or ENIG (easier hand-soldering)
Solder mask:    Green (both sides)
Silkscreen:     White top
Min drill:      0.3 mm (vias)
```

The 4 × Ø3.2 mm corner holes are **NPTH** (non-plated) — flagged correctly in the drill file.

---

## Assembly Notes

1. **Solder in height order** — passives first (resistors, C2), then IC socket, then C1, Q1, D1, LED, SW1, RV1, J1.
2. **C1 polarity** — the `+` marking on the silkscreen indicates the positive lead (connects toward J1 pin 1 / +5 V side).
3. **Q1 orientation** — flat face of TO-92 matches the flat edge on the silkscreen outline.
4. **D1 polarity** — cathode band (silver ring) toward the J1 side of the board.
5. **RV1 trimmer** — once assembled, drill or file a small slot in the joystick shell directly above the trimmer so it can be adjusted with a flat-head screwdriver without opening the joystick.
6. **LED** — optional. If omitted, leave LED1 and R3 unpopulated. The circuit works without them.
7. **Testing** — before installing in the joystick, power from a bench supply at 5 V (pins 5/8 of J1) and verify the LED blinks when SW1 is ON. Adjust RV1 and confirm the rate changes.

---

## Repository Structure

```
atari-autofire-pcb/
├── README.md
├── LICENSE                          ← CERN-OHL-P v2
├── .gitignore
│
├── hardware/
│   ├── AtariAutofire-Gerbers.zip    ← Upload this to fab
│   ├── BOM.csv
│   └── gerbers/
│       ├── AtariAutofire-F_Cu.gbr
│       ├── AtariAutofire-B_Cu.gbr
│       ├── AtariAutofire-F_Mask.gbr
│       ├── AtariAutofire-B_Mask.gbr
│       ├── AtariAutofire-F_SilkS.gbr
│       ├── AtariAutofire-B_SilkS.gbr
│       ├── AtariAutofire-F_Paste.gbr
│       ├── AtariAutofire-B_Paste.gbr
│       ├── AtariAutofire-Edge_Cuts.gbr
│       └── AtariAutofire-PTH.drl
│
├── docs/
│   └── images/
│       ├── concept.svg              ← Joystick cross-section render
│       ├── schematic.svg            ← Full circuit schematic
│       ├── pcb_top.svg              ← PCB top copper render
│       └── pcb_bottom.svg           ← PCB bottom GND plane render
│
└── src/
    └── generate_gerbers.py          ← Python script that produced all Gerbers
```

---

## Circuit Modifications

### Slower autofire (1–10 Hz)
Increase **C1** to **22 µF** or **47 µF**. Useful for games where very fast fire is counterproductive.

### Faster autofire (up to 50 Hz)
Reduce **C1** to **4.7 µF** and reduce **R1** to **470 Ω**. Be aware that most Atari games debounce the fire input, so above ~20 Hz may not register as additional shots.

### Adjustable duty cycle
Replace **R1** with a second trimmer to control the on/off balance independently. A **1N4148** across R1 or RV1 can be used to decouple charge and discharge paths.

### Second fire button support (DB9 pin 9 passthrough)
The current design wires the autofire output to pin 9. If your Atari variant uses pin 9 for a second button natively, swap the output to a dedicated wire soldered to the cable rather than the connector.

### Use with Commodore 64 / Amiga
The circuit is electrically identical — the DB9 joystick pinout is the same across Atari 8-bit, ST, Commodore 64, and Amiga. Plug in and use.

---

## License

This hardware design is released under the **CERN Open Hardware Licence Version 2 — Permissive (CERN-OHL-P v2)**.  
You are free to use, modify, and manufacture this design, commercially or otherwise, with attribution.  
See [`LICENSE`](LICENSE) for full terms.
