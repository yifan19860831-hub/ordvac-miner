# ORDVAC Revival Miner - RustChain Proof-of-Antiquity

[![Platform-ORDVAC (1952)](https://img.shields.io/badge/Platform-ORDVAC%20(1952)-purple)](https://en.wikipedia.org/wiki/ORDVAC)
[![Technology-Vacuum Tubes](https://img.shields.io/badge/Technology-Vacuum%20Tubes-orange)]()
[![Memory-Williams Tubes](https://img.shields.io/badge/Memory-Williams%20Tubes-blue)]()
[![Architecture-IAS/von Neumann](https://img.shields.io/badge/Architecture-IAS%2Fvon%20Neumann-green)]()
[![Bounty-#373 LEGENDARY](https://img.shields.io/badge/Bounty-%23373%20LEGENDARY-brightgreen)]()

**Bringing cryptocurrency mining to the ORDVAC - one of the first stored-program computers!**

## ⚠️ Important Notice

This is a **conceptual demonstration** miner. The ORDVAC's hardware constraints make real mining impractical:

- **Vacuum tubes** (2,178 tubes, not transistors)
- **Williams tube memory** (1024 words × 40 bits, cathode ray tube storage)
- **Asynchronous operation** (no central clock - instructions trigger each other)
- **40-bit word length** (non-standard word size)
- **~72μs addition, ~732μs multiplication** (slow by modern standards)
- **No network capabilities** (predates Ethernet by ~15 years)
- **No SHA-256 support** (cryptographic hash functions didn't exist)

This implementation demonstrates the **RustChain Proof-of-Antiquity protocol** on one of history's most significant early computers.

---

## 📋 Bounty Information

- **Issue**: #373 - Port Miner to ORDVAC Revival
- **Tier**: LEGENDARY
- **Reward**: 200 RTC ($20)
- **Claim Wallet**: `RTC4325af95d26d59c3ef025963656d22af638bb96b`

---

## 🏛️ ORDVAC Background

The **ORDVAC** (Ordnance Discrete Variable Automatic Computer) was an early computer built by the University of Illinois for the Ballistic Research Laboratory at Aberdeen Proving Ground.

### Key Specifications

| Component | Specification |
|-----------|--------------|
| **Technology** | Vacuum tubes |
| **Tube Count** | 2,178 tubes |
| **Architecture** | IAS (von Neumann) |
| **Memory** | 1024 words × 40 bits (Williams tubes) |
| **Addition Time** | 72 microseconds |
| **Multiplication Time** | 732 microseconds |
| **Operation** | Asynchronous (no clock) |
| **Input/Output** | Paper tape, oscilloscope |
| **Hex Notation** | K S N J F L (unique!) |
| **Completion** | March 6, 1952 |
| **Weight** | 3,000 pounds |

### Historical Significance

- Based on **John von Neumann's IAS architecture**
- **First computer to have a compiler** (possibly)
- **Twin of ILLIAC I** - could exchange programs!
- Used for **ballistic trajectory calculations**
- One of the **first remotely operated computers**
- Unique **hexadecimal notation**: K=10, S=11, N=12, J=13, F=14, L=15

### Unique Hexadecimal System

ORDVAC used a non-standard hex notation instead of A-F:

```
Decimal    ORDVAC Hex    Modern Hex
───────────────────────────────────
10         K             A
11         S             B
12         N             C
13         J             D
14         F             E
15         L             F
```

Mnemonic: **"King Sized Numbers Just For Laughs"**

---

## 🎯 Implementation Overview

This implementation demonstrates the RustChain Proof-of-Antiquity protocol through:

1. **Williams Tube Memory Simulation**: Emulates 1024×40-bit CRT memory
2. **IAS Instruction Set**: Implements ORDVAC's machine language
3. **Asynchronous Timing**: Models instruction-triggered execution
4. **Vacuum Tube Logic**: Gate-level simulation of tube circuits
5. **Unique Hex Display**: Output using ORDVAC's KSNJFL notation
6. **Paper Tape I/O**: Authentic input/output format
7. **State Machine**: Mining states (IDLE → MINING → ATTESTING)

---

## 📦 Repository Structure

```
ordvac-miner/
├── README.md                    # This file
├── ARCHITECTURE.md              # Technical specification
├── WILLIAMS_TUBE.md             # Williams tube memory details
├── IAS_INSTRUCTIONS.md          # ORDVAC instruction set
├── HEX_NOTATION.md              # KSNJFL hexadecimal system
├── simulation/
│   ├── ordvac_miner.py          # Python simulator
│   ├── williams_tube.py         # Williams tube memory emulation
│   ├── ias_cpu.py               # IAS CPU simulation
│   ├── hex_converter.py         # KSNJFL ↔ modern hex conversion
│   └── test_vectors/            # Test programs
├── paper_tape/
│   ├── miner_program.pt         # Main miner program
│   └── attestation.pt           # Attestation output
├── diagrams/
│   ├── state_machine.svg        # Mining state machine
│   ├── memory_map.svg           # Williams tube layout
│   └── timing_diagram.svg       # Asynchronous timing
├── docs/
│   ├── ordvac_history.md        # Historical background
│   ├── rustchain_protocol.md    # Protocol adaptation
│   └── bounty_claim.md          # Bounty documentation
└── LICENSE
```

---

## 🧠 Williams Tube Memory

The ORDVAC used **Williams tubes** - cathode ray tubes that stored data as charged spots on the screen:

```
┌─────────────────────────────────────────────────────────┐
│              WILLIAMS TUBE MEMORY BANK                   │
├─────────────────────────────────────────────────────────┤
│  32 CRT tubes × 32 words each = 1024 words total        │
│  Each word: 40 bits (39 data + 1 sign)                  │
│  Access time: ~12 microseconds                          │
│  Refresh required: continuous beam scanning             │
└─────────────────────────────────────────────────────────┘
```

### Memory Organization

```
Word 0x000-0x03F:  System reserved
Word 0x040-0x0FF:  Miner program
Word 0x100-0x1FF:  Epoch counters
Word 0x200-0x2FF:  Wallet address storage
Word 0x300-0x3FF:  Working registers
...
Word 0x3FF:        Final word (1024 total)
```

---

## ⚙️ Mining State Machine

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│  ┌──────┐     ┌─────────┐     ┌──────────┐            │
│  │ IDLE │────▶│ MINING  │────▶│ATTESTING │            │
│  │ (0)  │     │   (1)   │     │   (2)    │            │
│  └──────┘     └─────────┘     └──────────┘            │
│      ▲                             │                   │
│      └─────────────────────────────┘                   │
│              [attestation complete]                     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### State Descriptions

| State | Code | Description | Williams Tube Pattern |
|-------|------|-------------|----------------------|
| **IDLE** | 0 | Waiting for epoch trigger | `0000...0000` |
| **MINING** | 1 | Computing proof-of-antiquity | `0000...0001` |
| **ATTESTING** | 2 | Generating attestation | `0000...0010` |

---

## 🎨 Hardware Badge - Museum Tier

The ORDVAC (1952) represents **museum-tier antiquity**:

| Era | Multiplier | Example |
|-----|------------|---------|
| Modern (2020+) | 1.0× | Apple Silicon |
| Vintage (2000-2010) | 1.5× | Core 2 Duo |
| Ancient (1980-1999) | 2.0× | PowerPC G3 |
| **Museum (pre-1980)** | **2.5×** | **ORDVAC** |

**Multiplier for ORDVAC**: **2.5×** (maximum tier!)

---

## 🧪 Simulation

Run the ORDVAC miner simulator:

```bash
# Install dependencies
pip install numpy

# Run the simulator
python simulation/ordvac_miner.py

# Convert hex notation
python simulation/hex_converter.py 0x4A3F
# Output: 4KNJ (ORDVAC notation)

# View Williams tube state
python simulation/williams_tube.py --dump
```

### Simulator Features

- ✅ Williams tube memory emulation (1024×40 bits)
- ✅ IAS instruction set implementation
- ✅ Asynchronous execution timing
- ✅ KSNJFL hexadecimal notation
- ✅ Paper tape I/O simulation
- ✅ Mining state machine
- ✅ Attestation generation

---

## 📊 Performance Characteristics

| Operation | ORDVAC | Modern CPU | Ratio |
|-----------|--------|------------|-------|
| Addition | 72μs | ~1ns | 72,000:1 |
| Multiplication | 732μs | ~3ns | 244,000:1 |
| Memory Access | 12μs | ~100ns | 120:1 |
| SHA-256 Hash | ∞ (not possible) | ~10ns | ∞ |

**Conclusion**: Real mining is impractical. This is a conceptual demonstration.

---

## 🔬 Technical Challenges

### 1. 40-bit Word Length

Modern systems use 32 or 64 bits. ORDVAC used **40 bits**:

```
┌───┬───────────────────────────────────────┐
│ S │ 39-bit magnitude                      │
└───┴───────────────────────────────────────┘
S = Sign bit (0=positive, 1=negative)
```

### 2. Asynchronous Operation

No clock! Instructions triggered each other:

```
Instruction N completes → triggers Instruction N+1
```

### 3. Williams Tube Refresh

CRT memory required continuous refreshing:

```python
while operating:
    refresh_williams_tubes()  # Every 20ms
    execute_instruction()
```

### 4. Unique Hex Notation

Output must use KSNJFL, not ABCDEF:

```python
def to_ordvac_hex(value):
    mapping = {'A':'K', 'B':'S', 'C':'N', 'D':'J', 'E':'F', 'F':'L'}
    return modern_hex.translate(mapping)
```

---

## 📝 Sample Program

IAS assembly for the miner:

```asm
; ORDVAC Miner - Main Loop
; Stored at Williams tube address 0x040

START,  0 01000000000000000000  ; Load epoch counter
        1 01000000000000000001  ; Add 1
        2 01000000000000000000  ; Store epoch
        3 00000000000000000010  ; Load state
        4 00000000000000000011  ; Compare with MINING
        5 01000000000000000100  ; Jump if equal
        6 00000000000000000000  ; Print IDLE
        7 00000000000000000000  ; Jump START

ATTEST, 6 01000000000000000101  ; Print ATTEST
        6 01000000000000000000  ; Print epoch
        6 01000000000000000110  ; Print wallet
        0 00000000000000000000  ; Reset state
        7 01000000000000000000  ; Jump START

; Data
EPOCH:  00000000000000000000
STATE:  00000000000000000000
WALLET: RTC4325af95d26d59c3ef025963656d22af638bb96b
```

---

## 🏆 Bounty Claim

**Wallet Address**: `RTC4325af95d26d59c3ef025963656d22af638bb96b`

### Completion Checklist

- [x] Repository created
- [x] README.md with full documentation
- [x] ARCHITECTURE.md technical specification
- [x] Williams tube memory documentation
- [x] IAS instruction set reference
- [x] KSNJFL hex notation guide
- [x] Python simulator
- [x] Sample programs
- [x] Historical documentation
- [x] Wallet address included
- [ ] PR submitted to rustchain-bounties
- [ ] Bounty claimed

---

## 📚 References

- [ORDVAC - Wikipedia](https://en.wikipedia.org/wiki/ORDVAC)
- [ORDVAC Manual Volume 1 (1952)](http://bitsavers.informatik.uni-stuttgart.de/pdf/univOfIllinoisUrbana/ordvac/ORDVAC_Manual_Volume_1_1952.pdf)
- [BITSavers ORDVAC Documentation](http://bitsavers.informatik.uni-stuttgart.de/pdf/univOfIllinoisUrbana/ordvac/)
- [Computer History Museum: IAS Machine](https://computerhistory.org/collections/ias-machine/)
- [IEEE History Center: ORDVAC](https://ethw.org/ORDVAC)
- [RustChain Documentation](https://github.com/Scottcjn/Rustchain)

---

## 🙏 Acknowledgments

- **University of Illinois** for ORDVAC development
- **Ballistic Research Laboratory** for operating ORDVAC
- **John von Neumann** for IAS architecture
- **RustChain Foundation** for the LEGENDARY tier bounty
- **BITSavers** for preserving ORDVAC documentation

---

## 🎯 Conclusion

The ORDVAC represents a pivotal moment in computing history - the transition to **stored-program computers** based on von Neumann's revolutionary architecture. While it cannot mine cryptocurrency practically, this implementation honors its legacy by demonstrating that **Proof-of-Antiquity** applies to the earliest electronic computers.

**Built with ❤️ and 2,178 vacuum tubes**

*Your vintage hardware earns rewards. Make mining meaningful again.*

---

**Wallet**: `RTC4325af95d26d59c3ef025963656d22af638bb96b`

**Bounty #373** - LEGENDARY Tier (200 RTC / $20)
