# Williams Tube Memory - ORDVAC Storage System

## Overview

The ORDVAC used **Williams tubes** - cathode ray tubes that stored data as electrostatic charges on a phosphor screen. This was one of the first forms of random-access digital memory.

## Physical Characteristics

### Memory Bank Configuration

```
┌─────────────────────────────────────────────────────────┐
│              ORDVAC WILLIAMS TUBE BANK                   │
├─────────────────────────────────────────────────────────┤
│  32 CRT tubes                                           │
│  32 words per tube                                      │
│  40 bits per word (39 magnitude + 1 sign)              │
│  ─────────────────────────────────                      │
│  Total: 1,024 words (4,096 bytes equivalent)           │
└─────────────────────────────────────────────────────────┘
```

### Individual Tube Specifications

```
┌────────────────────────────────────────┐
│         Single Williams Tube           │
├────────────────────────────────────────┤
│  Type: 3-inch cathode ray tube        │
│  Storage: 32 words × 40 bits          │
│  Access time: ~12 microseconds        │
│  Refresh rate: ~50 Hz (20ms cycle)    │
│  Beam: Electron gun for read/write    │
│  Sense: Pickup plate for detection    │
└────────────────────────────────────────┘
```

## How Williams Tubes Work

### Storage Mechanism

1. **Write Operation**:
   - Electron beam deflects to target position
   - Beam charges phosphor at that spot
   - Charge represents binary 1, no charge = 0

2. **Read Operation**:
   - Beam scans the charged spot
   - Charge induces current in sense plate
   - Current detected = 1, no current = 0

3. **Refresh Requirement**:
   - Charges leak over time (~20ms)
   - Continuous scanning refreshes data
   - Similar to modern DRAM refresh

### Visual Representation

```
Williams Tube Face (32 word pattern)
┌────────────────────────────────┐
│ ● ○ ● ○ ● ○ ● ○  Word 0       │
│ ○ ● ○ ● ○ ● ○ ●  Word 1       │
│ ● ● ○ ○ ● ● ○ ○  Word 2       │
│ ○ ○ ● ● ○ ○ ● ●  Word 3       │
│ ...                            │
│ ○ ● ○ ● ● ○ ● ○  Word 31      │
└────────────────────────────────┘
  ↑
Electron beam scans continuously
```

## Memory Organization

### Address Mapping

```
Global Address    Tube    Local Address
────────────────────────────────────────
0x000-0x01F       0       0-31
0x020-0x03F       1       0-31
0x040-0x05F       2       0-31
...
0x3E0-0x3FF       31      0-31
```

### Miner Memory Layout

```
Address    Tube    Purpose
────────────────────────────────────────
0x000-0x03F   0-1   Boot / System
0x040-0x0FF   2-7   Miner program
0x100-0x17F   8-11  Epoch counters
0x180-0x1FF   12-15 State machine
0x200-0x2FF   16-23 Wallet storage
0x300-0x37F   24-27 Working registers
0x380-0x3FF   28-31 I/O buffers
```

## 40-bit Word Format

### Structure

```
┌───┬───────────────────────────────────────┐
│ S │ M38 M37 ... M2 M1 M0                  │
└───┴───────────────────────────────────────┘
│   │
│   └─ 39-bit magnitude
│
└─ Sign bit (0=positive, 1=negative)
```

### Numeric Range

```
Maximum positive:  2^39 - 1 = 549,755,813,887
Maximum negative: -(2^39 - 1) = -549,755,813,887
Zero: All 40 bits cleared
```

## Timing Characteristics

### Access Times

```
Operation              Time (μs)
────────────────────────────────
Address setup          2
Beam deflection        5
Charge sensing         3
Signal amplification   2
────────────────────────────────
Total read             12 μs
Total write            12 μs
```

### Refresh Cycle

```
Full refresh: 32 tubes × 32 words = 1,024 words
Refresh time: ~20 ms (50 Hz)
Refresh method: Continuous beam scanning
```

## Comparison to Modern Memory

| Characteristic | Williams Tube | Modern DRAM |
|----------------|---------------|-------------|
| **Technology** | CRT, vacuum | Semiconductor |
| **Density** | 32 words/tube | Gigabits/chip |
| **Access Time** | 12 μs | ~100 ns |
| **Refresh** | Required (20ms) | Required (64ms) |
| **Power** | ~10W/tube | ~0.1W/chip |
| **Size** | 3" diameter | mm² |
| **Year** | 1947 | 1966+ |

## Failure Modes

### Common Issues

1. **Charge Leakage**:
   - Spots fade if not refreshed
   - Results in bit errors
   - Solution: Maintain refresh cycle

2. **Beam Drift**:
   - Deflection calibration changes
   - Reads wrong spots
   - Solution: Periodic recalibration

3. **Phosphor Degradation**:
   - Screen wears over time
   - Reduced charge retention
   - Solution: Tube replacement

4. **Noise Sensitivity**:
   - External EMI affects sense plate
   - False reads
   - Solution: Shielding

## Simulation in ordvac_miner.py

### WilliamsTube Class

```python
class WilliamsTube:
    """Single CRT tube simulation"""
    
    WORDS_PER_TUBE = 32
    BITS_PER_WORD = 40
    
    def __init__(self, tube_number):
        self.tube_number = tube_number
        self.words = [0] * 32  # 32 words
        self.refresh_count = 0
    
    def read(self, address):
        # Simulate 12μs access
        time.sleep(12 / 1_000_000)
        return self.words[address]
    
    def write(self, address, value):
        # Mask to 40 bits
        self.words[address] = value & 0xFFFFFFFFFF
    
    def refresh(self):
        # Simulate CRT refresh
        self.refresh_count += 1
```

### WilliamsTubeBank Class

```python
class WilliamsTubeBank:
    """Complete 32-tube memory bank"""
    
    TUBES = 32
    TOTAL_WORDS = 1024
    
    def __init__(self):
        self.tubes = [WilliamsTube(i) for i in range(32)]
    
    def read(self, address):
        tube = address // 32
        local = address % 32
        return self.tubes[tube].read(local)
    
    def write(self, address, value):
        tube = address // 32
        local = address % 32
        self.tubes[tube].write(local, value)
    
    def refresh_all(self):
        for tube in self.tubes:
            tube.refresh()
```

## Historical Context

### Development

- **Invented**: 1947 by Freddie Williams and Tom Kilburn
- **First use**: Manchester Baby (1948)
- **ORDVAC adoption**: 1952
- **Peak usage**: 1950s
- **Obsolescence**: Mid-1960s (magnetic core memory)

### Legacy

Williams tubes were the first practical form of **random-access digital memory**. They proved that:

1. Electronic storage was feasible
2. Random access was possible (vs. sequential tape/drum)
3. Refresh-based memory could work

These concepts directly influenced **DRAM** design 20 years later!

## References

1. Williams, F.C. & Kilburn, T. (1948). "Electronic Digital Computer"
2. ORDVAC Manual Volume 1 (1952) - University of Illinois
3. "Williams Tube Memory" - Computer History Museum
4. BITSavers ORDVAC Documentation Collection

---

**Document**: WILLIAMS_TUBE.md  
**Project**: ORDVAC Revival Miner  
**Bounty**: #373 - LEGENDARY Tier  
**Wallet**: RTC4325af95d26d59c3ef025963656d22af638bb96b
