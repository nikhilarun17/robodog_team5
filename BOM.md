# TQ-1 Quadruped — Bill of Materials

*All 4 sections | Prices & weights approximate, mid-2026 | `*` = not installed on robot*

## Section 1 — Main Robot Components

| # | Item | Specification | Qty | Est. Cost (₹) | Source | Wt/unit (g) | Total Wt (g) | Notes |
|---|------|---------------|-----|---------------|--------|-------------|---------------|-------|
| 1 | STS3215 Smart Servo | Serial TTL, 7.4V, 30 kg·cm | 12 | 24,000 | Robu.in / Evelta | 57 | 684 | Most appropriate for now — may replace hip servos with STS3250 later |
| 2 | ESP32 DevKit V1 | 38-pin, dual core | 1 | 400 | Robu.in / Amazon | 10 | 10 | Dual core for task separation (gait loop / comms); cheaper than bulkier alternatives |
| 3 | Raspberry Pi 4 | 2GB RAM | 1 | 4,500 | Robu.in | 46 | 46 | Preferred over Pi 5/Orin (overkill) and Pi 3 (less RAM) |
| 4 | BNO055 IMU | 9-DoF I2C breakout module | 1 | 800 | Robu.in / Amazon | 5 | 5 | Hardware sensor fusion vs MPU6050 requiring software fusion |
| 5 | RPi Camera V3 | CSI ribbon, 12MP | 1 | 2,500 | Robu.in | 4 | 4 | |
| 6 | VL53L1X ToF Sensor | I2C ranging breakout | 1 | 500 | Robu.in / Amazon | 2 | 2 | |
| 7 | 3S LiPo Battery | 2200mAh, 30C, 11.1V | 2 | 2,400 | Amazon / Flipkart | 135 | 270 | 3S chosen over 2S (voltage headroom) and 4S (overkill for ~15 min runtime) |
| **SECTION 1 TOTAL** | | | | **35,100** | | | **1,021** | |

## Section 2 — Tools & Accessories

| # | Item | Specification | Qty | Est. Cost (₹) | Source | Wt/unit (g) | Total Wt (g) | Notes |
|---|------|---------------|-----|---------------|--------|-------------|---------------|-------|
| 1 | iMax B6 Balance Charger | For 3S LiPo, balance charge | 1 | 1,800 | Amazon / Flipkart | 400* | — | |
| 2 | LiPo Safe Bag | Fireproof storage bag | 1 | 300 | Amazon | 100* | — | |
| 3 | PLA Filament | 1kg roll, any colour | 1 | 900 | Amazon / local | 1000* | — | |
| 4 | M3 Screws + Standoffs | Assorted kit | 1 | 300 | Amazon / Robu.in | 80 | 80 | Installed on robot |
| 5 | Heat Shrink + Zip Ties | Cable management assorted | 1 | 200 | Amazon | 20 | 20 | Installed on robot |
| 6 | JST XH Crimping Tool | For JST data connectors | 1 | 800 | Amazon / Robu.in | 200* | — | |
| **SECTION 2 TOTAL** | | | | **4,300** | | | **—** | Mostly items that might already be on hand — budget TBD |

## Section 3 — PCB 1 (Power Distribution Board)

| # | Item | Specification | Qty | Est. Cost (₹) | Source | Wt/unit (g) | Total Wt (g) | Notes |
|---|------|---------------|-----|---------------|--------|-------------|---------------|-------|
| 1 | PCB Fabrication | 2-layer, JLCPCB or PCBWay | 1 | 600 | JLCPCB.com | 15 | 15 | |
| 2 | XT60 Connector | Male, panel mount — battery input | 1 | 80 | Robu.in / Amazon | 8 | 8 | |
| 3 | Blade Fuse Holder | 25A rated | 1 | 50 | Amazon | 5 | 5 | |
| 4 | Blade Fuse 25A | Spares | 3 | 30 | Amazon | 1 | 3 | |
| 5 | XL4016 Buck Converter | 11.1V → 7.4V, ≥8A — one per pair of legs | 2 | 1,000 | Amazon / Robu.in | 28 | 56 | One for front, one for back |
| 6 | LM2596 Buck Converter 3A | 11.1V → 5V for RPi | 1 | 180 | Amazon / Robu.in | 12 | 12 | |
| 7 | LM2596 Buck Converter 1A | 11.1V → 5V for ESP32 + sensors | 1 | 120 | Amazon / Robu.in | 10 | 10 | |
| 8 | IRF9540N PMOS | Reverse polarity protection at input | 1 | 50 | Robu.in / Amazon | 3 | 3 | Replaces Schottky diode — near-zero voltage drop |
| 9 | IRLZ44N MOSFET | N-channel TO-220, E-stop switch | 2 | 60 | Robu.in / Amazon | 3 | 6 | Buy 2 — keep one spare |
| 10 | XT30 Connector Female | PCB mount, servo power to legs | 4 | 240 | Robu.in / Amazon | 4 | 16 | One per leg |
| 11 | USB-C Breakout Board | 5V output to RPi | 1 | 100 | Robu.in / Amazon | 3 | 3 | |
| 12 | Latching Pushbutton | 5A rated, panel mount — hw E-stop | 1 | 80 | Amazon | 20 | 20 | Must be latching, not momentary |
| 13 | JST XH 2-pin Connector | 5V output to carrier board | 2 | 40 | Robu.in | 2 | 4 | |
| 14 | JST XH 3-pin Connector | E-stop signal line | 1 | 20 | Robu.in | 2 | 2 | |
| 15 | Electrolytic Cap 100µF | 25V, input/output smoothing | 4 | 40 | Robu.in / Amazon | 2 | 8 | |
| 16 | Ceramic Cap 100nF | High frequency decoupling | 6 | 30 | Robu.in | 1 | 3 | |
| 17 | Resistor 10kΩ | MOSFET gate pull-down | 4 | 10 | Robu.in | 0 | 0 | |
| 18 | Resistor 100Ω | MOSFET gate protection | 2 | 5 | Robu.in | 0 | 0 | |
| 19 | Resistor 330Ω | LED current limiting | 3 | 5 | Robu.in | 0 | 0 | |
| 20 | LED Red 3mm | E-stop status indicator | 1 | 5 | Robu.in | 0 | 0 | |
| 21 | LED Green 3mm | Power on indicator | 2 | 10 | Robu.in | 0 | 1 | |
| 22 | Screw Terminal 2-pin | 5.08mm pitch | 4 | 80 | Robu.in / Amazon | 3 | 12 | |
| **SECTION 3 TOTAL** | | | | **2,835** | | | **188** | |

## Section 4 — PCB 2 (MCU Carrier Board)

| # | Item | Specification | Qty | Est. Cost (₹) | Source | Wt/unit (g) | Total Wt (g) | Notes |
|---|------|---------------|-----|---------------|--------|-------------|---------------|-------|
| 1 | PCB Fabrication | 2-layer, JLCPCB or PCBWay | 1 | 600 | JLCPCB.com | 10 | 10 | |
| 2 | Female Pin Headers 19-pin | For ESP32 DevKit, 2.54mm pitch | 2 | 60 | Robu.in / Amazon | 3 | 6 | ESP32 plugs in from above |
| 3 | Tactile Button 6mm | Reset button | 1 | 10 | Robu.in | 1 | 1 | |
| 4 | Tactile Button 6mm | Boot / flash mode button | 1 | 10 | Robu.in | 1 | 1 | |
| 5 | JST XH 2-pin Connector | Servo data out — one per leg | 4 | 80 | Robu.in | 2 | 8 | Data only, no power |
| 6 | JST XH 4-pin Connector | IMU I2C (VCC GND SDA SCL) | 1 | 20 | Robu.in | 2 | 2 | |
| 7 | JST XH 3-pin Connector | RPi UART (TX RX GND) | 1 | 20 | Robu.in | 2 | 2 | |
| 8 | JST XH 2-pin Connector | E-stop signal in from PDB | 1 | 20 | Robu.in | 2 | 2 | |
| 9 | JST XH 2-pin Connector | 5V power in from PDB | 1 | 20 | Robu.in | 2 | 2 | |
| 10 | Resistor 1kΩ | UART half-duplex per channel | 6 | 10 | Robu.in | 0 | 1 | One per servo data channel |
| 11 | Resistor 4.7kΩ | I2C pull-up on SDA and SCL | 2 | 5 | Robu.in | 0 | 0 | Required for I2C to work |
| 12 | Resistor 330Ω | LED current limiting | 4 | 5 | Robu.in | 0 | 0 | |
| 13 | Electrolytic Cap 100µF | 16V, 5V rail decoupling | 2 | 20 | Robu.in | 2 | 4 | |
| 14 | Ceramic Cap 100nF | High frequency decoupling | 4 | 20 | Robu.in | 1 | 2 | |
| 15 | LED Green 3mm | Power on indicator | 1 | 5 | Robu.in | 0 | 0 | |
| 16 | LED Blue 3mm | Gait running indicator | 1 | 5 | Robu.in | 0 | 0 | |
| 17 | LED Red 3mm | E-stop triggered indicator | 1 | 5 | Robu.in | 0 | 0 | |
| **SECTION 4 TOTAL** | | | | **915** | | | **42** | |

## Estimated Robot Build Weight
*(one battery installed, tools excluded)*

| Component | Basis | Weight (g) |
|---|---|---|
| Servos (×12) | 57g × 12 | 684 |
| 3D printed frame + links | Estimated | 400–500 |
| Raspberry Pi 4 | Actual | 46 |
| One 3S LiPo 2200mAh | Actual | 135 |
| PDB (PCB + all components) | Estimated | ~120 |
| Carrier board (PCB + components) | Estimated | ~35 |
| ESP32 DevKit | Actual | 10 |
| Camera + IMU + ToF | Actual | 11 |
| Wiring + connectors | Estimated | ~60 |
| **TOTAL ESTIMATED BUILD WEIGHT** | | **~1,500–1,600 g** *(well under 6kg PS limit)* |

## Grand Total — All 4 Sections (Cost)

**₹43,150**

https://docs.google.com/spreadsheets/d/1tI_gWFsWaVbkf7AnP0_WS2GqK8ZSHfThh9NTzsJeDwQ/edit?gid=401972917#gid=401972917