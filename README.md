# Hockey Puck Passer

**[Русская версия](README_RU.md)**

A bench machine that passes hockey pucks one at a time. Pucks are loaded into a vertical magazine. A spring-loaded rotating arm picks the bottom puck and slings it forward through an exit channel. The cycle repeats every 5 seconds, about 12 pucks per minute.

![Cycle](docs/images/v6_cycle.gif)

> **Status: design stage.** The mechanics are modelled and checked by calculation and animation. The controller board is designed and reviewed, but the machine has **not been built or tested** yet. Treat all numbers as design values.

| | |
|---|---|
| ![Assembled unit](docs/images/v6_01_assembled.png) | ![Inside the housing](docs/images/v6_05_inside.png) |
| Assembled unit (V6) | Inside: frame, drive, spring, disc and magazine |

## Contents

- [How it works](#how-it-works)
- [Main data](#main-data)
- [Mechanisms](#mechanisms)
- [Electronics](#electronics)
- [Files](#files)
- [Design versions](#design-versions)
- [What is not finished](#what-is-not-finished)
- [License](#license)

## How it works

The motor runs continuously at one speed. Everything else is done by the mechanism.

1. **Cocking.** A gear motor turns the drive sprocket. A cam on the large sprocket pushes the crank of the main shaft, and the crank slowly stretches the main extension spring (about 4 s).
2. **Puck drop.** While the shaft turns slowly, the slot of the throwing disc passes under the magazine. The bottom puck drops onto the track floor. The steel claw of the disc pushes it, and the curved track wall holds it from outside.
3. **Shot.** At the dead point the spring passes over the shaft axis and starts pulling the crank forward. The crank runs away from the sprocket cam (free travel of almost a full turn), so the spring accelerates only the shaft and the disc. The chain, gearbox and motor do not feel the shock.
4. **Release.** The track wall ends, the puck slides outward along the claw, like a sling, and leaves forward through the exit channel.
5. **Braking.** After the shot the spring stretches again and stops the rotor by itself. A one-way clutch (CSK20) stops it from rolling back, at zero speed and without impact.
6. **Catch-up.** The sprocket, still turning at 12 rpm, reaches the crank again in about 3.6 s, and the next cycle starts.

With an empty magazine the rotor stops short of the dead point and does not fire again by itself.

| | |
|---|---|
| ![Shot](docs/images/v6_06_shot.png) | ![Throw phases, top view](docs/images/v5_throw_phases.png) |
| The spring releases, the puck is pushed out | Throw phases, top view (exit is at the bottom of the picture) |

## Main data

| Parameter | Value | Note |
|---|---|---|
| Cycle | 5 s, about 12 pucks/min | one turn of the large sprocket = one shot |
| Puck speed at exit | about 34–39 km/h | calculated for V5, crank radius 30 / 38 mm |
| Shot energy | 17–27 J | V5 calculation, adjustable by the crank pin radius (30 / 38 / 46 mm) |
| Motor | 12 V brushed DC gear motor, 60 W, 100:1 gearbox, 30 rpm at the output | 12 mm keyed shaft, 80 × 80 flange |
| Drive | chain 06B-1 (3/8"), sprockets Z12 → Z30, main shaft 12 rpm | spring-loaded idler sprocket Z15 |
| Main shaft | vertical, Ø15 / Ø20, two flanged bearing units FY 15 TF | |
| Throwing disc | Ø286 mm, steel claw arm and counterweight on a welded steel hub | plastic disc in V5, see the BOM for V6 |
| Frame | base plate 470 × 460 mm, sheet steel, levelling feet M12 | |
| Housing (V6) | 20 × 20 tube frame and 3D-printed PETG panels | each printed panel is smaller than 300 mm |
| Power | 12 V: mains power supply or car socket | 15 A fuse on the car cable |

## Mechanisms

### 1. Magazine

A removable cage of four Ø8 stainless rods and welded wire rings. It slides into a socket in the lid and rests on a flange. The bottom puck lies on the track floor; the rest of the stack rides above the disc with a gap of about 3 mm.

![Loading the magazine](docs/images/v6_03_loading.png)

### 2. Throwing disc and claw

The disc carries a slot for one puck and a steel claw. The force path is shaft → pin → hub → claw arm → claw plate, so the puck touches only steel. A counterweight near the hub balances the claw: the residual imbalance is about 58 g·mm, negligible at the shot speed.

| | | |
|---|---|---|
| ![Disc](docs/images/v5_disc_iso.png) | ![Exploded](docs/images/v5_disc_exploded.png) | ![Underside](docs/images/v5_disc_bottom.png) |
| Disc assembly (V5) | Exploded | Welded steel cross under the disc |

Rotating mass in V5: 0.86 kg, moment of inertia 35.8·10⁻⁴ kg·m². Details: [cad/V5/Диск/README.md](cad/V5/Диск/README.md).

### 3. Track

The floor the puck slides on, the curved wall that keeps it in the slot, and the exit channel. In V5 the track is four 3D-printed tiles. In V6 it is sheet metal. The wall ends at 186°: from there the puck leaves along the claw.

![Track](docs/images/v5_track_iso.png)

Details and the throw simulation: [cad/V5/Трек/README.md](cad/V5/Трек/README.md).

### 4. Crank, spring and one-way clutch

The top of the main shaft carries the stopper (one-way clutch CSK20 in its housing), the large sprocket on a 6004 bearing with a cam, the crank and the spring. The spring is anchored to a plate welded into the front-left corner of the frame and is pre-tensioned with an eye bolt.

| | |
|---|---|
| ![One-way clutch](docs/images/v6_10_clutch.png) | ![Crank drawing](docs/images/v5_drawing_crank.png) |
| One-way clutch CSK20 stops the spring rebound | V5 crank drawing |

Why a cam with free travel and not a one-way clutch inside the sprocket or a hard end stop: [cad/V5/Кривошип/README.md](cad/V5/Кривошип/README.md).

### 5. Drive and chain

Gear motor → coupling → drive shaft on two bearing units → sprocket Z12 → chain → sprocket Z30 on the main shaft. The gearbox does not carry the chain tension: the drive shaft does. A spring-loaded idler sprocket keeps the chain tight. The peak gearbox torque during cocking is below its rated value.

| | | |
|---|---|---|
| ![Motor](docs/images/v6_07_motor.png) | ![Chain](docs/images/v6_08_chain.png) | ![Tensioner](docs/images/v6_09_tensioner.png) |
| Gear motor, coupling, sprocket Z12 | Chain to sprocket Z30 | Idler sprocket Z15 |

### 6. Frame and housing

The frame is flat laser-cut steel sheet and welding, no bending. Shafts are turned parts. In V6 a 20 × 20 tube cage carries the printed panels: yellow base, white walls, blue lid with the control panel, motor cover and magazine socket.

| | |
|---|---|
| ![Housing removed](docs/images/v6_04_housing_removed.png) | ![Bottom](docs/images/v6_02_bottom.png) |
| Printed panels removed | Bottom: levelling feet and lower shaft bearing |

![V5 frame and drive drawing](docs/images/v5_drawing_drive.png)

## Electronics

The motor is driven by a dedicated controller board: **[PWM_FOR_DC_Motor](https://github.com/gridinwork/PWM_FOR_DC_Motor)** (STM32F107 + DRV8701 H-bridge gate driver, 12 V, up to 15 A continuous). All SMD parts are on the top side. The full description, schematic, Gerber, BOM and STEP are in that repository.

![Controller board](https://raw.githubusercontent.com/gridinwork/PWM_FOR_DC_Motor/main/images/3d_top.png)

| On the panel | Part | Function |
|---|---|---|
| RUN | 22 mm illuminated push button, NO contact | start |
| STOP | 22 mm illuminated push button, **NC** contact | stop; a broken wire also stops the motor |
| Emergency stop | 22 mm latching mushroom button, 1 NO + 1 NC | switches off the motor driver in hardware, without the firmware |
| Speed | 10 kΩ linear potentiometer | motor speed |
| Power | 12 V 150 W mains supply, or car socket via a fused cable; main switch | |

The emergency button does not disconnect the board and does not release a cocked spring. Before reaching into the mechanism, switch off the power and release the spring.

## Files

| Folder | What is inside |
|---|---|
| [cad/V6](cad/V6) | Full V6 assembly in STEP (zipped, 127 MB unpacked), BOM in English and Russian |
| [cad/V5](cad/V5) | V5 by assembly unit: every part in STEP, 3D-printed parts in STL, flat steel parts in DXF, drawings in PDF, CadQuery generators, calculations |
| [cad/V5/Анимация_V5](cad/V5/Анимация_V5) | Blender scripts for the assembly and working-cycle animations |
| [video](video) | V6 presentation, V5 working cycle, V5 disassembly / assembly / work |
| [docs/images](docs/images) | Pictures used in this description |

V5 folders and file names are in Russian: Диск = disc, Трек = track, Кривошип = crank, Привод = drive and frame. Each unit folder has its own README with a parts table and calculations.

**Regenerating V5 parts.** Python 3.12 with CadQuery. In each unit folder run the generator in this order: Диск → Трек → Кривошип → Привод (each reads the `*_params.json` of the previous ones):

```
py -3.12 gen_disc.py
```

Then `draw_*.py` for drawings and DXF, and `py -3.12 ../make_node_assy.py <unit>` for the unit assembly STEP.

## Design versions

- **V5:** the first full design of the mechanism: 3D-printed disc and track tiles, flat steel frame. All calculations (throw, spring, torque, braking) are made for V5 and its original spring.
- **V6 (latest):** the same working principle, reworked for production: metric chain 06B-1 with an idler, sheet-metal track, rigid coupling, a tube-frame housing with printed panels, a removable wire magazine. V6 is available as a finished STEP assembly and BOM.

## What is not finished

- **Main spring:** being re-selected. The spring in the V6 BOM is preliminary, and the throw numbers above will change with it.
- **Firmware** for the controller board: not written yet.
- **Prototype:** not built. Puck speed, spring travel, braking point and motor current must be measured on a real machine.
- **Purchased parts** (bearing units, coupling, clutch): dimensions in the models are simplified. Check them against the supplier datasheets before manufacturing.

Use at your own risk. The machine stores spring energy and throws a hard object: keep hands away from the disc, and do not stand in front of the exit.

## License

The mechanical design, drawings, models, scripts, pictures and videos in this repository are licensed under **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0](LICENSE)** (CC BY-NC-SA 4.0).

- You may copy, build, modify and share it, if you credit the author (**gridinwork**, with a link to this repository) and share your changes under the same license.
- Commercial use, including selling the machine, its parts or the design files, is not allowed without the author's permission.

The controller board is a separate project with its own license (Apache 2.0, derived from an open-source design): see [PWM_FOR_DC_Motor](https://github.com/gridinwork/PWM_FOR_DC_Motor).
