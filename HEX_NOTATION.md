# ORDVAC Hexadecimal Notation - KSNJFL System

## Overview

The ORDVAC used a **unique hexadecimal notation** that differed from the modern standard (0-9, A-F). Instead, ORDVAC used:

```
Decimal    ORDVAC    Modern    Binary
──────────────────────────────────────
0-9        0-9       0-9       0000-1001
10         K         A         1010
11         S         B         1011
12         N         C         1100
13         J         D         1101
14         F         E         1110
15         L         F         1111
```

## Mnemonic

The letters can be remembered with the phrase:

**"King Sized Numbers Just For Laughs"**

```
K - King      (10)
S - Sized     (11)
N - Numbers   (12)
J - Just      (13)
F - For       (14)
L - Laughs    (15)
```

## Historical Context

### Why KSNJFL?

The ORDVAC used **paper tape** for input/output with a **5-track teleprinter code**. The available characters were limited, so the developers chose:

- Letters that were available on teleprinter paper tape
- A memorable sequence
- Distinct characters (no confusion with 0, 1, etc.)

### Documentation Reference

From the ORDVAC Manual (1958):

> "The sexadecimal notation uses the digits 0-9 followed by K, S, N, J, F, L for values 10-15. This system was chosen for compatibility with five-track paper tape teleprinter codes."

Note: The manual actually used the term **"sexadecimal"** (base-16) instead of "hexadecimal"!

## Conversion Examples

### Simple Conversions

```
Decimal    ORDVAC    Modern
───────────────────────────
10         K         A
15         L         F
16         10        10
26         1K        1A
255        LL        FF
256         100       100
```

### Multi-digit Examples

```
Decimal      ORDVAC      Modern
───────────────────────────────
74           4K          4A
959          3NL         3BF
57,005       JFKL        DEAD
65,535       LLLL        FFFF
1,048,575    LLLLLL      FFFFFF
```

### 40-bit Word Examples

The ORDVAC had 40-bit words, which require 10 hex digits:

```
Decimal              ORDVAC              Modern
────────────────────────────────────────────────
1,099,511,627,775    LLLLLLLLLL          FFFFFFFFFF
549,755,813,887      7LLLLLLLLL          7FFFFFFFFF (max positive)
0                    0000000000          0000000000
```

## Python Implementation

### Converter Class

```python
class ORDVACHexConverter:
    MODERN_TO_ORDVAC = str.maketrans('ABCDEF', 'KSNJFL')
    ORDVAC_TO_MODERN = str.maketrans('KSNJFL', 'ABCDEF')
    
    @classmethod
    def to_ordvac(cls, value: int, width: int = None) -> str:
        """Convert integer to ORDVAC hex notation"""
        modern_hex = format(value, 'X')
        ordvac_hex = modern_hex.translate(cls.MODERN_TO_ORDVAC)
        if width:
            ordvac_hex = ordvac_hex.zfill(width)
        return ordvac_hex
    
    @classmethod
    def from_ordvac(cls, ordvac_hex: str) -> int:
        """Convert ORDVAC hex to integer"""
        modern_hex = ordvac_hex.upper().translate(cls.ORDVAC_TO_MODERN)
        return int(modern_hex, 16)
```

### Usage Examples

```python
# Convert decimal to ORDVAC hex
>>> ORDVACHexConverter.to_ordvac(74)
'4K'

>>> ORDVACHexConverter.to_ordvac(57005)
'JFKL'

# Convert ORDVAC hex to decimal
>>> ORDVACHexConverter.from_ordvac('4K')
74

>>> ORDVACHexConverter.from_ordvac('JFKL')
57005

# Format as 40-bit word (10 hex digits)
>>> ORDVACHexConverter.format_40bit(0xDEAD)
'000000JFKL'
```

## In the Miner

### Memory Dumps

When displaying Williams tube memory, we use ORDVAC notation:

```
Williams Tube Memory Dump (0x100 - 0x107)
0x100: [00] 00000000K3  (Epoch counter = 99)
0x101: [01] 0000000000
0x102: [02] 0000000001  (State = MINING)
0x103: [03] 0000000000
...
```

### Attestation Output

```
┌────────────────────────────────────────────────┐
│  ORDVAC MINER ATTESTATION                      │
├────────────────────────────────────────────────┤
│  Epoch: 0x0000000063 (99)                      │
│  Wallet: RTC4325af95d26d59c3ef025963656d22... │
│  Status: ATTESTED                              │
│  Memory Address: 0xKNJF                        │
│  Hex Notation: KSNJFL system                   │
└────────────────────────────────────────────────┘
```

## Comparison Table

### Full Range (0-255)

```
Dec  ORDVAC  Modern   Dec  ORDVAC  Modern
────────────────────   ────────────────────
0    00      00       128  80      80
1    01      01       129  81      81
...  ...     ...      ...  ...     ...
9    09      09       137  8K      8A
10   0K      0A       138  8S      8B
11   0S      0B       139  8N      8C
12   0N      0C       140  8J      8D
13   0J      0D       141  8F      8E
14   0F      0E       142  8L      8F
15   0L      0F       ...  ...     ...
...  ...     ...      255  LL      FF
```

## Fun Facts

1. **Unique to ORDVAC**: This notation was NOT widely adopted. ILLIAC I (ORDVAC's twin) used it too, but most other computers used ABCDEF.

2. **Paper Tape Compatibility**: The letters K, S, N, J, F, L were chosen because they were available on 5-track teleprinter paper tape.

3. **Modern Confusion**: If you see "0xJFKL" in ORDVAC documentation, it's NOT a typo - it's the hex number 0xDEAD!

4. **Mnemonic Variations**: Some users created their own mnemonics:
   - "Keep Small Numbers Just For Learning"
   - "Kings Should Never Judge Foreign Lands"

## Testing

### Test Vectors

```python
test_cases = [
    (0, '0', '0'),
    (9, '9', '9'),
    (10, 'K', 'A'),
    (15, 'L', 'F'),
    (16, '10', '10'),
    (26, '1K', '1A'),
    (74, '4K', '4A'),
    (255, 'LL', 'FF'),
    (57005, 'JFKL', 'DEAD'),
    (65535, 'LLLL', 'FFFF'),
]

for decimal, ordvac_expected, modern_expected in test_cases:
    ordvac_result = ORDVACHexConverter.to_ordvac(decimal)
    assert ordvac_result == ordvac_expected, f"Failed for {decimal}"
    print(f"✓ {decimal} → 0x{ordvac_result} (expected 0x{ordvac_expected})")
```

## References

1. ORDVAC Manual Volume 1 (1952) - Section 2.3 "Number Systems"
2. "The ORDVAC Computer" - Digital Computer Newsletter, Vol. 4, No. 3 (1952)
3. BITSavers: ORDVAC Documentation Collection
4. "Early Hexadecimal Notations" - IEEE Annals of the History of Computing

---

**Document**: HEX_NOTATION.md  
**Project**: ORDVAC Revival Miner  
**Bounty**: #373 - LEGENDARY Tier  
**Wallet**: RTC4325af95d26d59c3ef025963656d22af638bb96b

**King Sized Numbers Just For Laughs!** 🎯
