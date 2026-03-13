# ORDVAC Revival Miner - Architecture Specification

## 1. System Overview

This document describes the technical architecture for implementing a RustChain Proof-of-Antiquity miner on the ORDVAC (Ordnance Discrete Variable Automatic Computer) from 1952.

### 1.1 Design Goals

1. **Historical Accuracy**: Respect ORDVAC's actual capabilities (IAS architecture, Williams tubes)
2. **Conceptual Completeness**: Demonstrate all aspects of the RustChain protocol
3. **Educational Value**: Teach about early stored-program computers
4. **Bounty Compliance**: Meet all requirements for LEGENDARY tier bounty #373

### 1.2 Key Constraints

| Constraint | ORDVAC | Impact on Design |
|------------|--------|------------------|
| **Word Length** | 40 bits | Non-standard arithmetic |
| **Memory** | 1024 words × 40 bits (Williams tubes) | Limited storage, CRT refresh |
| **Architecture** | IAS (von Neumann) | Stored program concept |
| **Timing** | Asynchronous (no clock) | Instruction-triggered execution |
| **Speed** | 72μs add, 732μs multiply | Slow by modern standards |
| **Hex Notation** | KSNJFL (not ABCDEF) | Custom output formatting |

---

## 2. Hardware Abstraction

### 2.1 Williams Tube Memory Bank

The ORDVAC memory consisted of 32 Williams tubes, each storing 32 words:

```
┌─────────────────────────────────────────────────────────┐
│                 WILLIAMS TUBE MEMORY                     │
├─────────────────────────────────────────────────────────┤
│  Tube 0:   Words 0x000 - 0x01F  (32 words)             │
│  Tube 1:   Words 0x020 - 0x03F  (32 words)             │
│  Tube 2:   Words 0x040 - 0x05F  (32 words)             │
│  ...                                                     │
│  Tube 31:  Words 0x3E0 - 0x3FF  (32 words)             │
├─────────────────────────────────────────────────────────┤
│  Total: 32 tubes × 32 words = 1024 words                │
│  Each word: 40 bits (39 magnitude + 1 sign)            │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Miner Memory Allocation

```
Address Range    Purpose                    Size
─────────────────────────────────────────────────
0x000-0x03F      System / Boot code         64 words
0x040-0x0FF      Miner program              192 words
0x100-0x17F      Epoch counters             128 words
0x180-0x1FF      State machine              128 words
0x200-0x2FF      Wallet address (ASCII)     256 words
0x300-0x37F      Working registers          128 words
0x380-0x3BF      Temporary storage          64 words
0x3C0-0x3FF      I/O buffers                64 words
─────────────────────────────────────────────────
Total: 1024 words (full memory)
```

### 2.3 CPU Registers

The IAS architecture had these key registers:

```
Register    Size      Purpose
─────────────────────────────────────────
AC          40 bits   Accumulator (arithmetic)
MQ          40 bits   Multiplier-Quotient
IBR         40 bits   Instruction Buffer Right
IR          8 bits    Instruction Register
MAR         10 bits   Memory Address Register
PC          10 bits   Program Counter (0-1023)
```

---

## 3. Data Representation

### 3.1 40-bit Word Format

```
┌───┬───────────────────────────────────────┐
│ S │ M38 M37 ... M2 M1 M0                  │
└───┴───────────────────────────────────────┘
S  = Sign bit (0=positive, 1=negative)
M0-M38 = Magnitude bits (39 bits)
```

### 3.2 Number Range

```
Maximum positive: 2^39 - 1 = 549,755,813,887
Maximum negative: -(2^39 - 1) = -549,755,813,887
Zero: All bits cleared
```

### 3.3 Character Encoding

For ASCII output (6-bit BCD or 7-bit ASCII):

```
Character    ORDVAC Encoding
────────────────────────────
A-Z          01-26 (6-bit)
0-9          00-09 (6-bit BCD)
Space        00 (special)
```

---

## 4. IAS Instruction Set

The ORDVAC used the IAS instruction set with 8-bit opcodes:

### 4.1 Instruction Format

```
┌─────────┬─────────────────────────────────┐
│ Opcode  │ Address (10 bits)               │
│ (8 bits)│ (0-1023)                        │
└─────────┴─────────────────────────────────┘
Total: 20 bits per instruction (stored in left half of 40-bit word)
```

### 4.2 Key Instructions

| Opcode | Mnemonic | Operation | Cycles |
|--------|----------|-----------|--------|
| 0x00 | LOAD | AC ← M[X] | 72μs |
| 0x01 | STORE | M[X] ← AC | 72μs |
| 0x02 | ADD | AC ← AC + M[X] | 72μs |
| 0x03 | SUB | AC ← AC - M[X] | 72μs |
| 0x04 | MUL | AC,MQ ← AC × M[X] | 732μs |
| 0x05 | DIV | AC,MQ ← AC ÷ M[X] | 732μs |
| 0x06 | CMP | Compare AC with M[X] | 72μs |
| 0x07 | JZ | Jump if AC=0 | 72μs |
| 0x08 | JMP | Unconditional jump | 72μs |
| 0x09 | OUT | Output to paper tape | Variable |

---

## 5. Unique Hexadecimal Notation

ORDVAC used a non-standard hex system:

### 5.1 Conversion Table

```
Decimal    ORDVAC    Modern    Binary
──────────────────────────────────────
10         K         A         1010
11         S         B         1011
12         N         C         1100
13         J         D         1101
14         F         E         1110
15         L         F         1111
```

### 5.2 Mnemonic

**"King Sized Numbers Just For Laughs"**

### 5.3 Examples

```
Modern    ORDVAC    Decimal
──────────────────────────
0x4A      0x4K      74
0x3BF     0x3NL     959
0xFFFF    0xLLLL    65535
0xDEAD    0xJFKL    57005
```

---

## 6. State Machine Design

### 6.1 Mining States

```
┌──────────────────────────────────────────────────────────┐
│                                                          │
│    ┌─────────────┐                                       │
│    │   INITIAL   │                                       │
│    │   (0x000)   │                                       │
│    └──────┬──────┘                                       │
│           │ [POWER-ON]                                   │
│           ▼                                              │
│    ┌─────────────┐      [EPOCH TRIGGER]      ┌─────────┐│
│    │    IDLE     │───────────────────────────▶│ MINING  ││
│    │   (0x001)   │                            │ (0x002) ││
│    └──────┬──────┘                            └────┬────┘│
│           │                                        │     │
│           │                                        │ [✓] │
│           │                                        ▼     │
│           │                                   ┌─────────┐│
│           │                                   │ATTESTING││
│           │                                   │ (0x003) ││
│           │                                   └────┬────┘│
│           │                                        │     │
│           └────────────────────────────────────────┘     │
│                      [OUTPUT COMPLETE]                    │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### 6.2 State Encoding in Williams Tubes

```
State       Address     Pattern (40-bit)
────────────────────────────────────────────
INITIAL     0x180       0x0000000000
IDLE        0x180       0x0000000001
MINING      0x180       0x0000000002
ATTESTING   0x180       0x0000000003
```

---

## 7. Asynchronous Timing

### 7.1 No Central Clock

Unlike modern computers, ORDVAC had **no clock**. Instructions triggered each other:

```
Instruction N finishes 
    ↓ (completion signal)
Instruction N+1 starts
    ↓ (completion signal)
Instruction N+2 starts
```

### 7.2 Timing Chain

```
┌──────────┐    ┌──────────┐    ┌──────────┐
│  LOAD    │───▶│   ADD    │───▶│  STORE   │
│  72μs    │    │  72μs    │    │  72μs    │
└──────────┘    └──────────┘    └──────────┘
     │               │               │
     ▼               ▼               ▼
  Complete        Complete        Complete
     │               │               │
     └───────────────┴───────────────┘
              Next instruction
```

### 7.3 Simulation Model

```python
class AsynchronousCPU:
    def execute(self, instruction):
        # Wait for previous instruction to complete
        while not self.previous_complete:
            pass
        
        # Execute current instruction
        self.current_time += instruction.cycles
        self.previous_complete = True
        
        # Trigger next instruction
        self.trigger_next()
```

---

## 8. Williams Tube Physics

### 8.1 CRT Memory Operation

Williams tubes stored data as **charged spots** on a phosphor screen:

```
┌─────────────────────────────────────────┐
│  ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌─┐     │
│  │●│ │ │ │●│ │ │ │ │ │●│ │ │ │ │  ... │  ← Charged spots
│  └─┘ └─┘ └─┘ └─┘ └─┘ └─┘ └─┘ └─┘     │
│                                         │
│  Electron beam scans continuously       │
│  Refresh rate: ~50 Hz                   │
└─────────────────────────────────────────┘
```

### 8.2 Refresh Requirement

```python
def williams_tube_refresh():
    """Williams tubes need continuous refresh"""
    while computer_running:
        for tube in range(32):
            scan_beam(tube)  # Recharge phosphor spots
        sleep(0.02)  # 20ms refresh cycle
```

### 8.3 Memory Access Pattern

```
1. MAR loaded with address (10 bits)
2. Beam deflects to target spot
3. Sense wire detects charge (read) or beam charges spot (write)
4. Access complete, triggers next instruction
Total: ~12 microseconds
```

---

## 9. Mining Algorithm (Conceptual)

### 9.1 Proof-of-Antiquity Adaptation

Since ORDVAC cannot perform SHA-256:

```
Symbolic Proof = EPOCH_NUMBER || WALLET || TIMESTAMP

Where:
- EPOCH_NUMBER: 40-bit integer at 0x100
- WALLET: ASCII string at 0x200
- TIMESTAMP: 40-bit integer at 0x101
```

### 9.2 Main Loop

```asm
; Pseudo-IAS assembly
LOOP:   LOAD    0x100          ; Load epoch
        ADD     0x101          ; Increment
        STORE   0x100          ; Store back
        
        LOAD    0x180          ; Load state
        CMP     0x181          ; Compare with MINING
        JZ      ATTEST         ; If mining, attest
        
        OUT     0x300          ; Print "IDLE"
        JMP     LOOP

ATTEST: OUT     0x301          ; Print "ATTEST"
        OUT     0x100          ; Print epoch
        OUT     0x200          ; Print wallet
        LOAD    0x182          ; Load IDLE state
        STORE   0x180          ; Reset state
        JMP     LOOP
```

### 9.3 Timing per Epoch

```
Operation               Time
─────────────────────────────
Load epoch              72μs
Add increment           72μs
Store epoch             72μs
State check             72μs
Output (3 chars)        ~1ms
─────────────────────────────
Total per epoch         ~1.3ms
Epochs per second       ~770
```

---

## 10. Vacuum Tube Logic

### 10.1 Tube Types Used

```
Tube Type       Count    Purpose
────────────────────────────────────
6J6             400      Logic gates
6SN7            600      Flip-flops (memory)
6V6             500      Power amplification
6X5             200      Rectifiers
5U4G            100      Power supply
CRT (Williams)  32       Memory
────────────────────────────────────
Total           2,178
```

### 10.2 Basic Gate Implementation

```
NOT Gate (Inverter):
     +250V
      │
     ┌┴┐
     │ │ Plate resistor
     └┬┘
      ├─── Output
      │
     ┌┴┐
     │ │ 6J6 tube
     └┬┘
      │
     GND
     
Input → Grid
Output inverted at plate
```

### 10.3 Flip-Flop (Binary Storage)

```
      ┌───────────┐
 A ───┤ 6SN7 Tube ├──── Q
      │  (Dual)   │
 B ───┤           ├──── Q̅
      └───────────┘
      
Stores 1 bit per tube pair
```

---

## 11. Paper Tape I/O

### 11.1 Format

```
┌───┬───┬───┬───┬───┬───┬───┬───┐
│ 8 │ 7 │ 6 │ 5 │ 4 │ 3 │ 2 │ 1 │
├───┼───┼───┼───┼───┼───┼───┼───┤
│ S │D6 │D5 │D4 │D3 │D2 │D1 │D0 │
└───┴───┴───┴───┴───┴───┴───┴───┘
S = Sprocket (always punched)
D0-D6 = Data (7 bits)
```

### 11.2 Attestation Output

```
Character Sequence:
"EPOCH: 0x4K2F\n"
"WALLET: RTC4325af95d26d59c3ef025963656d22af638bb96b\n"
"STATUS: ATTESTED\n"
"ANTIQUITY: MUSEUM_TIER (2.5x)\n"
```

---

## 12. Simulation Architecture

### 12.1 Python Components

```
ordvac_miner.py
├── WilliamsTubeBank    # 32 tubes × 32 words
├── IAS_CPU             # CPU simulation
├── AsynchronousTimer   # No-clock timing
├── HexConverter        # KSNJFL ↔ ABCDEF
├── PaperTapeIO         # I/O emulation
└── MinerStateMachine   # Mining logic
```

### 12.2 Accuracy Targets

- ✅ 40-bit word arithmetic
- ✅ Williams tube refresh modeling
- ✅ Asynchronous instruction timing
- ✅ IAS instruction set
- ✅ KSNJFL hex output
- ✅ Paper tape format

---

## 13. Testing Strategy

### 13.1 Unit Tests

- Williams tube read/write
- 40-bit arithmetic operations
- Hex notation conversion
- State machine transitions

### 13.2 Integration Tests

- Full mining cycle
- Paper tape I/O
- Asynchronous timing chain

### 13.3 Historical Validation

- Compare with ORDVAC manual
- Validate against IAS architecture docs
- Cross-reference with BITSavers materials

---

## 14. References

1. "ORDVAC Manual Volume 1" (1952) - University of Illinois
2. "Description of the IAS Computer" - von Neumann (1946)
3. BITSavers ORDVAC Documentation Collection
4. IEEE History Center: ORDVAC
5. Computer History Museum: IAS Machine

---

**Document Version**: 1.0  
**Last Updated**: 2026-03-13  
**Author**: RustChain Bounty Hunter  
**Wallet**: RTC4325af95d26d59c3ef025963656d22af638bb96b  
**Bounty**: #373 - LEGENDARY Tier (200 RTC)
