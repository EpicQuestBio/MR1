# Bill of Materials (BOM) — MR1 Nanopore Reader

This document provides the complete, authoritative Bill of Materials for the **MR1 Nanopore Reader (MR1)** system, organized across mechanical components, fluidic fittings, raw stock materials, custom printed circuit boards, and key active electronic components.

---

## 1. Mechanical Components & Fasteners

| Item Description | Sourcing / Specification | Qty | Role & Notes | Sourcing Link |
| :--- | :--- | :---: | :--- | :--- |
| **M3 Heat-Set Threaded Inserts** | Brass, M3 x 4mm x 5mm OD | 16 | Installs into `Housing_Case_Reader`, `Housing_Lid_Reader`, and `Housing_Pump_Case` | [Generic / McMaster 94180A333](https://www.mcmaster.com/94180A333/) |
| **M3x10mm Socket Head Cap Screws** | Stainless Steel 304/316 | 16 | Case assembly, lid clamping, and corner fastening | [Generic / McMaster 91292A113](https://www.mcmaster.com/91292A113/) |
| **M3x16mm Socket Head Cap Screws** | Stainless Steel 304/316 | 4 | Long corner mounting fasteners through housing standoffs | [Generic / McMaster 91292A115](https://www.mcmaster.com/91292A115/) |
| **Silicone O-Rings (CS 1.78mm)** | AS568-011, 50A/70A Silicone | 8 | Seals 1/8" NPT adapters and flowcell fluid port interfaces | [McMaster 1173N011](https://www.mcmaster.com/1173N011/) |
| **M75×8mm Torque Cap & Ratchet** | 3D Printed PETG / Nylon | 1 | Parametric clamping cap with built-in spring ratchet (`src/torque_cap.py`) | Staged STL in `exports/stl/` |
| **Pressure Puck & Finger Grips** | 3D Printed PETG / Polycarbonate | 1 | Distributes even compressive clamping force across flowcell stack | Staged STL in `exports/stl/` |
| **3D Printed Adjustable Spacer** | 3D Printed PETG / PVDF (0.1–0.2 mm layers) | 1 | 3.6 mm adjustable spacer with component relief cavities for inverted Amplifier PCB (`src/spacers.py`) | Staged STL in `exports/stl/` |
| **Polypropylene (PP) Shim** | 0.030" (0.762 mm) Solid PP Sheet | 1 | Chemical barrier and precision thickness adjustment shim (`src/spacers.py`) | [McMaster 8742K11](https://www.mcmaster.com/8742K11/) |
| **Delrin Stock Spacer Blocks** | 0.125" (3.175 mm) & 0.270" (6.858 mm) Acetal | 1-2 | Coarse structural backing and stack-up spacer blocks (`src/spacers.py`) | [McMaster 8572K14](https://www.mcmaster.com/8572K14/) |

---

## 2. Microfluidic Tubing, Adapters & Fittings

To eliminate reagent dilution and achieve low dead-volume (<150 µL total loop volume) for precious biological nanopore analytes, all lines utilize standardized **1/16" OD (~1.59 mm) microbore tubing** and 1/16" micro-barb / 1/4-28 flat-bottom fittings (mirroring `wiring/reader_tubing.yaml`):

| Item Description | Sourcing / Part Number | Qty | Role & Notes | Sourcing Link |
| :--- | :--- | :---: | :--- | :--- |
| **1/16" Barb x 1/8" NPT Natural PP Adapter** | Cole-Parmer / McMaster | 4 | Threads into Plate 1 Base Hex for bottom fluidic microbore coupling | [McMaster 5463K361](https://www.mcmaster.com/) |
| **Alternative 1/16" Barb x 1/4-28 Adapter** | Idex Health & Science P-658 | 4 | Inert Tefzel/PEEK flat-bottom microfluidic fitting for zero dead volume | [Idex Health & Science](https://www.idex-hs.com/) |
| **Female Luer Panel Mount to 1/16" Barb** | FluidControl24 FTLLB210-1 | 8 | 1/4-28 UNF panel mount for 1/16" ID/OD microbore tubing. 4 for Reader, 4 for Pump | [FluidControl24](https://www.fluidcontrol24.com/) |
| **Bulkhead Luer Lock Adapter (Microbore)** | Ark-Plas LJX39-PP0-16 | 8 | ISO standard precision microbore luer lock bulkheads | [Ark-Plas Fitting](https://www.ark-plas.com/) |
| **FEP Microbore Tubing (1/16" OD x 0.020" ID)** | Chemfluor / Saint-Gobain (0.5 mm ID) | 1 m | Ultra-low protein binding feed line from pump to Cis chamber ($210^\circ$, ~40 µL/m) | [Cole-Parmer 06406-60](https://www.coleparmer.com/) |
| **PharMed BPT Peristaltic Tubing (0.51 mm ID)** | Saint-Gobain PharMed BPT (0.51 mm ID x 2.11 mm OD) | 1 m | High-fatigue-life microbore tubing inside Takasago/peristaltic pump head | [Cole-Parmer 96880-00](https://www.coleparmer.com/) |
| **Silicone Microbore Tubing (1/16" OD x 1/32" ID)** | Platinum-Cured Lab Grade (0.8 mm ID) | 2 m | Flexible microbore drain lines for Cis outlet ($30^\circ$) and Trans inlet ($330^\circ$) | [McMaster 5188K11](https://www.mcmaster.com/) |
| **PEEK Microbore Tubing (1/16" OD x 0.020" ID)** | High-Purity Chromatography PEEK (0.5 mm ID) | 1 m | Rigid inert line for Trans chamber recirculation/waste ($150^\circ$, ~40 µL/m) | [Cole-Parmer PEEK](https://www.coleparmer.com/) |

---

## 3. Raw Stock Materials & Casting Reagents

| Item Description | Specification | Qty | Application |
| :--- | :--- | :---: | :--- |
| **Polypropylene (PP) Sheet** | 1/4" (6.35 mm) x 12" x 12" Natural PP | 1 | CNC milled into Plate 1 Base Hex and Plate 3 Top Hex |
| **Translucent Silicone Sheet** | 1/16" (1.5875 mm) x 3" x 9", 50A Durometer | 1 | Laser-cut / punch-cut into intermediate sealing gaskets |
| **PDMS Casting Kit** | Dow Sylgard 184 (Base + Curing Agent) | 0.5 kg | Casts high-precision `Cast_Nanopore_Wafer_Gasket` in SLA mold |
| **Solid-State Nanopore Chips** | 4x4 x 0.5 mm Silicon die. Options: (a) Commercial SiNx (10-50 nm membrane, 2-10 nm pore); (b) Kent reference die (200 nm membrane, 10 µm window, 100 nm pore) | As needed | Central sensing element with sub-10 nm or 100 nm nanopore aperture |
| **Ag/AgCl Ribbon Electrode Foil** | 0.25 mm x 1.0 mm Silver/Silver Chloride | 0.5 m | Dual-sided Cis and Trans internal chamber electrodes |

---

## 4. Custom Printed Circuit Boards (PCBs)

| Board Name | Substrate & Layer Stackup | Dimensions | Description & Role | Fabrication Package |
| :--- | :--- | :---: | :--- | :--- |
| **MR1 Main Board** | 4-Layer FR4 High-TG, ENIG finish, 1.6 mm | 80.0 x 60.0 mm | Core ESP32-S3 DAQ motherboard with split GNDA/GND & VDDA/3V3 planes, dual DAC, USB-C | `exports/MR1_Gerbers.zip` |
| **Cartridge Amplifier** | 2-Layer 0.8 mm FR4/Rogers, ENIG, guarded | 55.0 x 51.96 mm | Femtoampere LMP7721 transimpedance amplifier mounted beneath cell | `exports/Amplifier_Gerbers.zip` |
| **PTFE Interposer** | 2-Layer PTFE Teflon ZYF300CA-C (0.76 mm / 0.8 mm, ENIG 1 U", 1 oz Cu, $D_k=2.94$, $D_f=0.0016$) | 55.0 x 51.96 mm | Passive microfluidic flowcell barrier with 12-pin guarded pogo target, bare Teflon channel mask relief | `Interposer/Interposer.kicad_pcb` |
| **Rigid Backing Anvil** | 6.0 mm Delrin (POM-H) / Anodized Aluminum 6061-T6 | 55.0 x 51.96 mm | Clamps 2-layer PTFE interposer against 12 pogo spring loads (~9.6 N total load) preventing viscoelastic creep | `exports/Bottom_Pusher_Plate.step` |
| **Pump Controller Hub** | 4-Layer FR4 High-TG, 1.6 mm, 2 oz copper | 88.0 x 88.0 mm | STM32G431 MCU, STUSB4500 USB-PD sink, dual DRV8837C, ABP2 sensors | `Pump/Pump.kicad_pcb` |

---

## 5. Critical Active & Passive Electronic Components

| Component Reference | Manufacturer & Part Number | LCSC Part # / Equivalent | Package | Qty | Subsystem & Function |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **U2 (Amplifier)** | TI LMP7721MA/NOPB | [`C124427`](https://www.lcsc.com/search?q=C124427) (`LMP7721MA/NOPB`) | SOIC-8 | 1 | Route 1 (Path 1): 3 fA ultra-low input bias current precision TIA for sub-5 nm pores |
| **R1 (Amplifier)** | Ohmite MOX-300001007FE / TE HB1100MFZRE | `HVC0805T1007JET` / `MOX-300001007FE` | 0805/1206 | 1 | Route 1 (Path 1): 1.0 GΩ ±1.0% precision high-megohm TIA feedback resistor |
| **C1 (Amplifier)** | Murata GJM1555C1H2R0BB01D | [`C161316`](https://www.lcsc.com/search?q=C161316) / [`C1544`](https://www.lcsc.com/search?q=C1544) (Basic) | 0402 | 1 | Route 1 (Path 1): 2.0 pF ±0.1 pF C0G/NP0 non-piezoelectric feedback capacitor |
| **U5 (Amplifier)** | TI OPA2192IDR | [`C110074`](https://www.lcsc.com/search?q=C110074) (`OPA2192IDR`) | SOIC-8 | 1 | Route 2 (Path 2): Dual precision op-amp (Unit 1 = Micropore TIA, Unit 2 = Low-Z Guard Buffer driving GUARD_WIDE) |
| **U17, U19 (Amplifier)** | Analog Devices / Maxim Integrated MAX4564EUA+T | Mouser: `700-MAX4564EUA+` / [`C2673296`](https://www.lcsc.com/search?q=C2673296) | µMAX-8 / MSOP-8 | 2 | Precision low-voltage dual-supply (±1.8V to ±6V) SPDT analog switches (Ron ~ 40 Ω, Rail-to-Rail): U17 selects Route 1 vs Route 2 into ADC (`Signal_Return`); U19 isolates Cis wideband TIA during Route 1 operation. |
| **R10 (Amplifier)** | Yageo RC0402FR-07100KL | [`C60491`](https://www.lcsc.com/search?q=C60491) / [`C25741`](https://www.lcsc.com/search?q=C25741) (Basic) | 0402 | 1 | Route 2 Micropore TIA: 100.0 kΩ ±1.0% thin film feedback resistor (±20.48 µA full scale) |
| **C3 (Amplifier)** | Wurth 885012005058 / Murata GRM1555C1H150JA01D | [`C33148`](https://www.lcsc.com/search?q=C33148) / [`C1556`](https://www.lcsc.com/search?q=C1556) (Basic) | 0402 | 1 | Route 2 Micropore TIA: 15.0 pF ±5% C0G/NP0 feedback capacitor (106.1 kHz bandwidth) |
| **U16 (Amplifier)** | ADI LTC6268IS8#TRPBF | [`C689169`](https://www.lcsc.com/search?q=C689169) (`LTC6268IS8#TRPBF`) | SOIC-8 | 1 | 500 MHz ultra-low bias current FET-input post-gain amplifier |
| **U6 (Amplifier)** | ADI ADA4940-1ACPZ-R7 | [`C529241`](https://www.lcsc.com/search?q=C529241) (`ADA4940-1ACPZ-R7`) | LFCSP-16 | 1 | Ultra-low power, low-distortion fully differential ADC driver |
| **U13 (Amplifier)** | Analog Devices AD4011BRMZ / AD4000BRMZ | [`C2839157`](https://www.lcsc.com/search?q=C2839157) (`AD4011BRMZ`) | MSOP-10 | 1 | 16-Bit 500 kSPS pseudo-differential SAR ADC mounted on Amplifier board |
| **U18 (Amplifier)** | Analog Devices / Maxim Integrated MAX6070BAUT25+T | Mouser: `700-MAX6070BAUT25+T` / [`C138814`](https://www.lcsc.com/search?q=MAX6070BAUT25%2BT) | SOT-23-6 | 1 | Ultra-low noise (4.8 µVp-p), high-precision (±0.08%, 6 ppm/°C) 2.500V voltage reference for ADC VREF |
| **C44 (Amplifier)** | Walsin / Yageo 0402B104K500NT / 04025C104KAT2A | [`C15255`](https://www.lcsc.com/search?q=C15255) (Basic) | 0402 | 1 | 0.1 µF 50V X7R noise-reduction bypass capacitor on MAX6070 FILTER pin |
| **Q4 (Amplifier)** | ON Semi MMBT3906LT1G | [`C20526`](https://www.lcsc.com/search?q=C20526) (`MMBT3906`) | SOT-23 | 1 | PNP transistor inverter for WEEP_SENSE active-low fault latch |
| **U14 (Amplifier)** | TI LP5907MFX-1.8/NOPB | [`C92498`](https://www.lcsc.com/search?q=C92498) (`LP5907MFX-1.8/NOPB`) | SOT-23-5 | 1 | 250 mA ultra-low-noise 1.8V LDO regulator for ADC supply |
| **U9 (MR1)** | Microchip MCP4822-E/SN | [`C16040`](https://www.lcsc.com/search?q=C16040) (`MCP4822-E/SN`) | SOIC-8 | 1 | Dual 12-bit SPI DAC with internal 2.048V bandgap reference for pore bias |
| **U8 (MR1)** | Espressif ESP32-S3-MINI-1U-N8 | [`C2980299`](https://www.lcsc.com/search?q=C2980299) (`ESP32-S3-MINI-1U-N8`) | Module | 1 | 240 MHz dual-core MCU with native USB CDC-ACM and Wi-Fi |
| **U1 (MR1)** | TI LM27762DSSR | [`C473398`](https://www.lcsc.com/search?q=C473398) (`LM27762DSSR`) | WSON-12 | 1 | Low-noise positive/negative charge-pump regulated dual supply |
| **U2 (MR1)** | ADI LT3094EDD#TRPBF | [`C670493`](https://www.lcsc.com/search?q=C670493) (`LT3094EDD#TRPBF`) | DFN-12 | 1 | Ultra-low noise, high-PSRR negative linear regulator (`VSSA`) |
| **U4 (MR1)** | ADI LT3045EDD#TRPBF | [`C514420`](https://www.lcsc.com/search?q=C514420) (`LT3045EDD#TRPBF`) | DFN-12 | 1 | Ultra-low noise, high-PSRR positive linear regulator (`VDDA`) |
| **U3 (MR1)** | TI OPA197IDGKT | [`C133554`](https://www.lcsc.com/search?q=C133554) (`OPA197IDGKT`) | VSSOP-8 | 1 | 36V precision rail-to-rail analog conditioning operational amplifier |
| **U13 (MR1)** | ADI ADR4520ARZ-R7 | [`C659578`](https://www.lcsc.com/search?q=C659578) (`ADR4520ARZ-R7`) | SOIC-8 | 1 | Ultra-low noise, high-accuracy 2.048V precision voltage reference |
| **U7, U12 (MR1)** | TI SN65220DBVR | [`C21787`](https://www.lcsc.com/search?q=C21787) (`SN65220DBVR`) | SOT-23-6 | 2 | Single USB port transient voltage suppressor (TVS) |
| **U33 (MR1)** | ON Semi NCP163ASN330T1G | [`C136082`](https://www.lcsc.com/search?q=C136082) (`NCP163ASN330T1G`) | TSOP-5 | 1 | 600 mA low-noise 3.3V LDO linear regulator |
| **U1 (Pump)** | STMicroelectronics STM32G431CBU6 | [`C529356`](https://www.lcsc.com/search?q=C529356) (`STM32G431CBU6`) | UFQFPN-48 | 1 | 170 MHz ARM Cortex-M4 motor control & pressure telemetry MCU |
| **U2 (Pump)** | STMicroelectronics STUSB4500QTR | [`C2678061`](https://www.lcsc.com/search?q=C2678061) (`STUSB4500QTR`) | QFN-24 | 1 | Autonomous USB-PD Sink controller (negotiates 9V/12V/15V/20V) |
| **U3 (Pump)** | Texas Instruments TPS54302DDAR | [`C9864`](https://www.lcsc.com/search?q=C9864) (`TPS54302DDAR`) | SOIC-8 | 1 | 4.5V to 28V input, 3A synchronous step-down buck converter |
| **U4 (Pump)** | STMicroelectronics LD39050PU33R | [`C91206`](https://www.lcsc.com/search?q=C91206) (`LD39050PU33R`) | SOT-23-5/DFN | 1 | 500 mA low-noise 3.3V LDO regulator for Pump MCU |
| **U5 (Pump)** | Texas Instruments TPS22916 / TPS22918 | [`C131941`](https://www.lcsc.com/search?q=C131941) (`TPS22918DBVR` eq.) | WLCSP/SOT | 1 | 5.5V, 2A low-leakage controlled load switch |
| **U6 (Pump)** | Texas Instruments TS3USB221RSER | [`C130085`](https://www.lcsc.com/search?q=C130085) (`TS3USB221RSER`) | QFN-10 | 1 | >1.1 GHz USB 2.0 high-speed signal multiplexer |
| **U7, U8 (Pump)** | Texas Instruments DRV8837CDSGR | [`C191000`](https://www.lcsc.com/search?q=C191000) (`DRV8837CDSGR`) | WSON-8 | 2 | 1.8A low-voltage H-bridge motor drivers with PWM interface |
| **U9 / SEN1 (Pump)** | Honeywell ABP2DANT015PGAA3XX | `GZP6847D-C100KPP` (0–100 kPa I2C eq.) | SMT Barb | 1 | 0-15 psi gauge digital I2C pressure sensor (Cis line) |
| **U10 / SEN2 (Pump)** | Honeywell ABP2DANT005PGAA3XX | `GZP6847D-C040KPP` (0–40 kPa I2C eq.) | SMT Barb | 1 | 0-5 psi gauge digital I2C pressure sensor (Trans line) |
| **P1–P12 (Pogo Pins)**| LCSC C5221285 (YTC1P-6030-01) / Mill-Max 0906 | [`C5221285`](https://www.lcsc.com/search?q=C5221285) (`YTC1P-6030-01`) | SMT 1-Pin | 12 | 12x Discrete SMT pogo pins on Amplifier F.Cu: 9.0 mm free length, 7.5 mm working compressed height, 2.0 mm SMT collar, 0.8 N spring force |
| **J7 (Amp & MR1)** | Xunpu FPC-05F-14PH15 | [`C2856818`](https://www.lcsc.com/product-detail/FFC-FPC-Connectors_XUNPU-FPC-05F-14PH15_C2856818.html) | SMT 14-Pin | 2 | 14-position, 0.5 mm pitch, horizontal bottom-contact FFC/FPC receptacle (1 on Cartridge Amplifier, 1 on MR1 Motherboard; JLCPCB/LCSC in stock) |
| **W_FFC (Interconnect)**| SHOU HAN `FFC-0.5-14P-150mm-B` / Molex 15166-0158 / Würth 687614150002 | [`FFC-0.5-14P-150mm-B`](https://www.lcsc.com/search?q=FFC-0.5-14P-150mm-B) | 14P FFC | 1 | 14-conductor, 0.5 mm pitch, 150 mm length, Type B (opposite-side contacts) flat flexible cable; routed through lid channel (`Y=-27.5 mm`) with U-bend + 180° axial twist between `F.Cu`-up `MR1` `J7` and flipped `F.Cu`-down `Amplifier` `J7` |
| **J_POGO1 (Amp/Int)**| Mill-Max 821-22-012-10-000101 / 824-22-012 | [`C49451500`](https://www.lcsc.com/search?q=C49451500) (`PG2541` series eq.) | 12-Pin DIL | 1 pr | 12-Pin guarded spring pogo header & ENIG target pad array (legacy layout) |
| **Motors** | Diitao / Kamoer 12V Peristaltic Pump | — | DC Gearbox | 2 | Peristaltic pump heads for Cis and Trans automated fluid delivery |

---

## 6. JLCPCB Prototype & Minimum Order Quantity (MOQ) Component Pricing

JLCPCB prototype SMT assembly has a standard minimum order quantity (MOQ) of **5 boards** for PCB fabrication and assembly. Components sourced directly from the LCSC/JLCPCB parts library have individual purchasing MOQs (typically 1–5 units for active ICs and connectors, and 10–50 units for standard basic 0402 passives).

### 6.1. Component BOM Cost by Subsystem (Components Only)

The table below breaks down the raw component BOM cost per board and for a prototype batch of 5 boards ($N = 5$):

| Subsystem Board | Unique BOM Lines | Total SMT Placements | Component BOM Cost (Per Board) | Component BOM Cost (MOQ Qty 5) | Dominant Cost Drivers |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **MR1 Main Board** | 43 | 111 | **$26.00** | **$130.00** | ADR4520 ref ($4.80), LT3094/LT3045 LDOs ($6.50), ESP32-S3 ($3.20), MCP4822 ($2.10), LM27762 ($1.85) |
| **Cartridge Amplifier** | 41 | 79 | **$51.20** | **$256.00** | AD4011 ADC ($14.00), LMP7721 TIA ($8.50), P1–P12 Mill-Max pogos ($4.62), LTC6268 ($4.50), 1 GΩ R1 ($4.50), ADA4940-1 ($3.80) |
| **PTFE Interposer** | 1 | 0 | **$0.00** | **$0.00** | Pure passive microfluidic interface (uses Ag/AgCl foil and ENIG pogo landing targets; no SMT components) |
| **Pump Controller** | 20 | 27 | **$29.00** | **$145.00** | ABP2 Cis/Trans pressure sensors ($17.00), STM32G431 ($3.10), STUSB4500 ($2.40), dual DRV8837C drivers ($1.50) |
| **Total System Electronics** | **105** | **217** | **$106.20** | **$531.00** | Complete 4-board electronics set |

### 6.2. Total PCBA Prototype Cost per Board (Qty 5 Batch: Fab + SMT Setup + Components)

For a standard prototype run of 5 fully assembled sets from JLCPCB:

| Board | Substrate / Layer Count | Bare PCB Fab (5 pcs) | JLCPCB SMT Setup, Stencil & Solder Fees | Component BOM (5 pcs) | Total Batch Cost (5 Boards) | Total Assembled Cost (Per Board) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **MR1 Main Board** | 4-Layer FR-4 (JLC04161H, ENIG) | $22.00 | $83.00 | $130.00 | **$235.00** | **$47.00** |
| **Cartridge Amplifier** | 2-Layer Rogers RO4350B (ENIG) | $55.00 | $69.00 | $256.00 | **$380.00** | **$76.00** |
| **PTFE Interposer** | 2-Layer PTFE Teflon ZYF300CA-C (0.76 mm, ENIG 1 U", 1 oz Cu) | $70.24 | $0.00 *(Bare PCB)* | $0.00 | **$70.24** | **$14.05** |
| **Pump Controller** *(Optional)* | 2-Layer / 4-Layer FR-4 (HASL/ENIG) | $18.00 | $47.00 | $145.00 | **$210.00** | **$42.00** |
| **Full System Set (w/ Pump)** | — | **$165.24** | **$199.00** | **$531.00** | **$895.24** | **$179.05 / set** |

> [!NOTE]
> **Verified JLCPCB PTFE Quote Breakdown (5 pcs)**:
> - Special Offer Base Teflon 2-layer Fab: $50.00
> - Surface Finish (ENIG 1 U"): $16.90
> - Via Plating Method (Horizontal Electroless Copper Plating): $3.34
> - **Total Fab (Web Price)**: **$70.24** (*$68.24 via JLCPCB Desktop Client*).
> - Estimated Shipping (UPS Express Saver DDP, 2–4 business days): **$25.99**.

---

### 6.3. RC1 Standalone MR1 Reader Prototype Order (Without Pump)

For Release Candidate 1 (RC1), the automated syringe pump module is deferred. The complete standalone MR1 reader consists of a 3-board electronics set (Main Board, Cartridge Amplifier, and PTFE Interposer):

| Standalone Item | Fab / SMT Specification | Batch Qty | Unit Cost | Extended Cost (Batch of 5) |
| :--- | :--- | :---: | :---: | :---: |
| **MR1 Main Reader Board** | 4-Layer FR-4, ENIG, Full JLCPCB SMT Assembly | 5 pcs | $47.00 | $235.00 |
| **Cartridge Amplifier Board** | 2-Layer Rogers RO4350B, ENIG, Full JLCPCB SMT Assembly | 5 pcs | $76.00 | $380.00 |
| **PTFE Interposer Board** | 2-Layer PTFE Teflon ZYF300CA-C (0.76 mm), ENIG 1 U", Bare PCB | 5 pcs | $14.05 | $70.24 |
| **Subtotal Electronics Fab & Assembly** | **3-Board Reader Set (5 complete instruments)** | **5 sets** | **$137.05** | **$685.24** |
| **Estimated Shipping (UPS Express Saver / DDP)** | Consolidated delivery (0.5 kg total weight) | 1 order | — | ~$25.99 – $32.00 |
| **Total Estimated RC1 Prototype Order** | **5 Complete Standalone MR1 Readers** | **5 sets** | **~$142.25** | **~$711.23 – $717.24** |


