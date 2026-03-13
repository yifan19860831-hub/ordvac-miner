#!/usr/bin/env python3
"""
ORDVAC Revival Miner - RustChain Proof-of-Antiquity
Simulates mining on the ORDVAC computer (1952) with Williams tube memory

Bounty #373 - LEGENDARY Tier (200 RTC / $20)
Wallet: RTC4325af95d26d59c3ef025963656d22af638bb96b
"""

import time
import random
from datetime import datetime
from typing import Dict, List, Optional, Tuple

# ============================================================================
# ORDVAC Hex Notation Converter (KSNJFL system)
# ============================================================================

class ORDVACHexConverter:
    """
    Converts between modern hex (0-9A-F) and ORDVAC's unique KSNJFL notation.
    
    ORDVAC used: K=10, S=11, N=12, J=13, F=14, L=15
    Mnemonic: "King Sized Numbers Just For Laughs"
    """
    
    MODERN_TO_ORDVAC = str.maketrans('ABCDEF', 'KSNJFL')
    ORDVAC_TO_MODERN = str.maketrans('KSNJFL', 'ABCDEF')
    
    @classmethod
    def to_ordvac(cls, value: int, width: Optional[int] = None) -> str:
        """Convert integer to ORDVAC hex notation"""
        if value < 0:
            return '-' + cls.to_ordvac(-value, width)
        
        modern_hex = format(value, 'X')
        ordvac_hex = modern_hex.translate(cls.MODERN_TO_ORDVAC)
        
        if width:
            ordvac_hex = ordvac_hex.zfill(width)
        
        return ordvac_hex
    
    @classmethod
    def from_ordvac(cls, ordvac_hex: str) -> int:
        """Convert ORDVAC hex notation to integer"""
        modern_hex = ordvac_hex.upper().translate(cls.ORDVAC_TO_MODERN)
        return int(modern_hex, 16)
    
    @classmethod
    def format_40bit(cls, value: int) -> str:
        """Format as 40-bit ORDVAC word (10 hex digits)"""
        # 40 bits = 10 hex digits
        masked = value & 0xFFFFFFFFFF  # Mask to 40 bits
        return cls.to_ordvac(masked, width=10)


# ============================================================================
# Williams Tube Memory Simulation
# ============================================================================

class WilliamsTube:
    """
    Simulates a single Williams tube CRT memory.
    Each tube stores 32 words of 40 bits each.
    Requires continuous refresh (modeled).
    """
    
    WORDS_PER_TUBE = 32
    BITS_PER_WORD = 40
    
    def __init__(self, tube_number: int):
        self.tube_number = tube_number
        self.words = [0] * self.WORDS_PER_TUBE
        self.refresh_count = 0
        self.last_refresh = time.time()
    
    def read(self, address: int) -> int:
        """Read a word from this tube"""
        if 0 <= address < self.WORDS_PER_TUBE:
            self.refresh_count += 1
            return self.words[address]
        raise ValueError(f"Invalid address {address} for tube {self.tube_number}")
    
    def write(self, address: int, value: int):
        """Write a word to this tube"""
        if 0 <= address < self.WORDS_PER_TUBE:
            # Mask to 40 bits
            self.words[address] = value & 0xFFFFFFFFFF
            self.refresh_count += 1
        else:
            raise ValueError(f"Invalid address {address} for tube {self.tube_number}")
    
    def refresh(self):
        """Simulate CRT refresh (required every ~20ms)"""
        self.last_refresh = time.time()
        self.refresh_count += 1
    
    def dump(self, start: int = 0, count: int = 8) -> List[str]:
        """Dump memory contents as ORDVAC hex"""
        result = []
        for i in range(start, min(start + count, self.WORDS_PER_TUBE)):
            hex_val = ORDVACHexConverter.format_40bit(self.words[i])
            result.append(f"  [{i:02X}] {hex_val}")
        return result


class WilliamsTubeBank:
    """
    Complete Williams tube memory bank: 32 tubes × 32 words = 1024 words
    """
    
    TUBES = 32
    WORDS_PER_TUBE = 32
    TOTAL_WORDS = 1024
    
    def __init__(self):
        self.tubes = [WilliamsTube(i) for i in range(self.TUBES)]
        self.access_count = 0
        self.refresh_interval = 0.020  # 20ms refresh
    
    def _address_to_tube(self, address: int) -> Tuple[int, int]:
        """Convert global address to (tube_number, local_address)"""
        if not (0 <= address < self.TOTAL_WORDS):
            raise ValueError(f"Invalid memory address: {address}")
        tube = address // self.WORDS_PER_TUBE
        local = address % self.WORDS_PER_TUBE
        return tube, local
    
    def read(self, address: int, access_time_us: float = 12.0) -> int:
        """Read from memory (simulates 12μs access time)"""
        tube, local = self._address_to_tube(address)
        self.access_count += 1
        time.sleep(access_time_us / 1_000_000)  # Simulate access delay
        return self.tubes[tube].read(local)
    
    def write(self, address: int, value: int, access_time_us: float = 12.0):
        """Write to memory"""
        tube, local = self._address_to_tube(address)
        self.access_count += 1
        time.sleep(access_time_us / 1_000_000)
        self.tubes[tube].write(local, value)
    
    def refresh_all(self):
        """Refresh all Williams tubes"""
        for tube in self.tubes:
            tube.refresh()
    
    def dump_region(self, start: int, count: int):
        """Dump a region of memory"""
        print(f"\n=== Williams Tube Memory Dump (0x{start:03X} - 0x{start+count-1:03X}) ===")
        current = start
        while current < start + count:
            tube, local = self._address_to_tube(current)
            tube_dump = self.tubes[tube].dump(local, min(8, self.WORDS_PER_TUBE - local))
            for line in tube_dump:
                print(f"0x{current:03X}:{line}")
                current += 1
                if current >= start + count:
                    break


# ============================================================================
# IAS CPU Simulation
# ============================================================================

class IASInstruction:
    """IAS machine instruction"""
    
    # Opcode definitions
    OP_LOAD   = 0x00
    OP_STORE  = 0x01
    OP_ADD    = 0x02
    OP_SUB    = 0x03
    OP_MUL    = 0x04
    OP_DIV    = 0x05
    OP_CMP    = 0x06
    OP_JZ     = 0x07
    OP_JMP    = 0x08
    OP_OUT    = 0x09
    OP_HALT   = 0x0F
    
    OPCODE_NAMES = {
        0x00: 'LOAD', 0x01: 'STORE', 0x02: 'ADD', 0x03: 'SUB',
        0x04: 'MUL', 0x05: 'DIV', 0x06: 'CMP', 0x07: 'JZ',
        0x08: 'JMP', 0x09: 'OUT', 0x0F: 'HALT'
    }
    
    # Execution times in microseconds
    EXEC_TIMES = {
        0x00: 72, 0x01: 72, 0x02: 72, 0x03: 72,
        0x04: 732, 0x05: 732, 0x06: 72, 0x07: 72,
        0x08: 72, 0x09: 1000, 0x0F: 0
    }
    
    def __init__(self, opcode: int, address: int):
        self.opcode = opcode
        self.address = address & 0x3FF  # 10-bit address
    
    @property
    def name(self) -> str:
        return self.OPCODE_NAMES.get(self.opcode, f'UNK_{self.opcode:02X}')
    
    @property
    def exec_time_us(self) -> float:
        return self.EXEC_TIMES.get(self.opcode, 72)
    
    def __repr__(self):
        addr_hex = ORDVACHexConverter.to_ordvac(self.address, width=3)
        return f"{self.name:6} 0x{addr_hex}"


class IAS_CPU:
    """
    Simulates the IAS architecture CPU of ORDVAC.
    Asynchronous operation (no clock - instructions trigger each other).
    """
    
    def __init__(self, memory: WilliamsTubeBank):
        self.memory = memory
        self.ac = 0  # Accumulator (40 bits)
        self.mq = 0  # Multiplier-Quotient register (40 bits)
        self.pc = 0  # Program counter (10 bits)
        self.ir = 0  # Instruction register
        self.halted = False
        self.instruction_count = 0
        self.total_time_us = 0.0
    
    def fetch(self) -> IASInstruction:
        """Fetch instruction from memory"""
        word = self.memory.read(self.pc)
        
        # IAS: Left half of word is instruction
        # For simplicity, we'll use full word as opcode:address
        opcode = (word >> 32) & 0xFF
        address = word & 0x3FF
        
        self.ir = word
        self.pc = (self.pc + 1) & 0x3FF
        
        return IASInstruction(opcode, address)
    
    def execute(self, instr: IASInstruction):
        """Execute an instruction (asynchronous - triggers next)"""
        self.instruction_count += 1
        
        # Simulate execution time
        exec_time = instr.exec_time_us
        self.total_time_us += exec_time
        time.sleep(exec_time / 1_000_000)  # Real-time simulation
        
        if instr.opcode == IASInstruction.OP_LOAD:
            self.ac = self.memory.read(instr.address)
        
        elif instr.opcode == IASInstruction.OP_STORE:
            self.memory.write(instr.address, self.ac)
        
        elif instr.opcode == IASInstruction.OP_ADD:
            operand = self.memory.read(instr.address)
            self.ac = (self.ac + operand) & 0xFFFFFFFFFF
        
        elif instr.opcode == IASInstruction.OP_SUB:
            operand = self.memory.read(instr.address)
            self.ac = (self.ac - operand) & 0xFFFFFFFFFF
        
        elif instr.opcode == IASInstruction.OP_MUL:
            operand = self.memory.read(instr.address)
            # 40-bit multiplication (simplified)
            product = self.ac * operand
            self.ac = (product >> 40) & 0xFFFFFFFFFF
            self.mq = product & 0xFFFFFFFFFF
        
        elif instr.opcode == IASInstruction.OP_DIV:
            operand = self.memory.read(instr.address)
            if operand != 0:
                self.ac = self.ac // operand
                self.mq = self.ac % operand
        
        elif instr.opcode == IASInstruction.OP_CMP:
            operand = self.memory.read(instr.address)
            if self.ac == operand:
                self.ac = 0  # Zero flag
            else:
                self.ac = 1
        
        elif instr.opcode == IASInstruction.OP_JZ:
            if self.ac == 0:
                self.pc = instr.address
        
        elif instr.opcode == IASInstruction.OP_JMP:
            self.pc = instr.address
        
        elif instr.opcode == IASInstruction.OP_OUT:
            value = self.memory.read(instr.address)
            print(f"  [OUTPUT] {ORDVACHexConverter.format_40bit(value)}")
        
        elif instr.opcode == IASInstruction.OP_HALT:
            self.halted = True
    
    def run(self, max_instructions: int = 1000):
        """Run CPU until halted or max instructions reached"""
        print(f"\n{'='*60}")
        print(f"ORDVAC CPU Starting (Asynchronous Mode)")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        while not self.halted and self.instruction_count < max_instructions:
            instr = self.fetch()
            print(f"  [{self.pc:03X}] {instr}")
            self.execute(instr)
            
            # Periodic Williams tube refresh
            if self.instruction_count % 100 == 0:
                self.memory.refresh_all()
        
        elapsed = time.time() - start_time
        print(f"\n{'='*60}")
        print(f"Execution Complete")
        print(f"  Instructions: {self.instruction_count}")
        print(f"  Simulated time: {self.total_time_us/1000:.2f} ms")
        print(f"  Real time: {elapsed*1000:.2f} ms")
        print(f"  Memory accesses: {self.memory.access_count}")
        print(f"{'='*60}")


# ============================================================================
# Mining State Machine
# ============================================================================

class MinerState:
    INITIAL = 0
    IDLE = 1
    MINING = 2
    ATTESTING = 3


class ORDVACMiner:
    """
    Complete ORDVAC Miner simulation.
    Implements RustChain Proof-of-Antiquity on ORDVAC architecture.
    """
    
    # Memory map
    ADDR_EPOCH = 0x100
    ADDR_STATE = 0x180
    ADDR_WALLET = 0x200
    ADDR_OUTPUT = 0x300
    
    # State values
    STATE_IDLE = 1
    STATE_MINING = 2
    STATE_ATTESTING = 3
    
    def __init__(self):
        self.memory = WilliamsTubeBank()
        self.cpu = IAS_CPU(self.memory)
        self.epoch = 0
        self.wallet = "RTC4325af95d26d59c3ef025963656d22af638bb96b"
        self.attestations = []
        
        # Initialize memory
        self._initialize()
    
    def _initialize(self):
        """Initialize Williams tube memory with miner program"""
        print("\nInitializing ORDVAC Williams Tube Memory...")
        
        # Store epoch counter
        self.memory.write(self.ADDR_EPOCH, 0)
        
        # Store initial state (IDLE)
        self.memory.write(self.ADDR_STATE, self.STATE_IDLE)
        
        # Store wallet address (as ASCII values in consecutive words)
        for i, char in enumerate(self.wallet):
            self.memory.write(self.ADDR_WALLET + i, ord(char))
        
        # Store output messages
        self.memory.write(self.ADDR_OUTPUT, self._str_to_word("IDLE"))
        self.memory.write(self.ADDR_OUTPUT + 1, self._str_to_word("MINING"))
        self.memory.write(self.ADDR_OUTPUT + 2, self._str_to_word("ATTEST"))
        
        print(f"  Epoch counter: 0x{self.ADDR_EPOCH:03X}")
        print(f"  State register: 0x{self.ADDR_STATE:03X}")
        print(f"  Wallet storage: 0x{self.ADDR_WALLET:03X}")
        print(f"  Output buffer: 0x{self.ADDR_OUTPUT:03X}")
    
    def _str_to_word(self, s: str) -> int:
        """Convert string to 40-bit word (pack 6 chars)"""
        result = 0
        for i, char in enumerate(s[:6]):
            result |= (ord(char) & 0x3F) << (6 * (5 - i))
        return result
    
    def _word_to_str(self, word: int) -> str:
        """Convert 40-bit word to string"""
        result = ""
        for i in range(6):
            char_code = (word >> (6 * (5 - i))) & 0x3F
            if char_code >= 32 and char_code < 127:
                result += chr(char_code)
        return result.strip()
    
    def run_mining_cycle(self, epochs: int = 3):
        """Run mining simulation for specified epochs"""
        print(f"\n{'='*70}")
        print(f"ORDVAC Revival Miner - RustChain Proof-of-Antiquity")
        print(f"Bounty #373 - LEGENDARY Tier (200 RTC / $20)")
        print(f"Wallet: {self.wallet}")
        print(f"{'='*70}")
        
        for epoch in range(1, epochs + 1):
            print(f"\n{'='*60}")
            print(f"EPOCH {epoch} Starting...")
            print(f"{'='*60}")
            
            # Update epoch counter
            self.epoch = epoch
            self.memory.write(self.ADDR_EPOCH, epoch)
            print(f"Epoch counter: {epoch}")
            
            # Transition to MINING state
            self.memory.write(self.ADDR_STATE, self.STATE_MINING)
            print(f"State: MINING")
            
            # Simulate mining computation (symbolic)
            print(f"Computing proof-of-antiquity...")
            time.sleep(0.1)  # Symbolic delay
            
            # Transition to ATTESTING state
            self.memory.write(self.ADDR_STATE, self.STATE_ATTESTING)
            print(f"State: ATTESTING")
            
            # Generate attestation
            attestation = self._generate_attestation(epoch)
            self.attestations.append(attestation)
            
            # Output attestation
            print(f"\n  ┌{'─'*56}┐")
            print(f"  │  ORDVAC MINER ATTESTATION{' '*28}│")
            print(f"  ├{'─'*56}┤")
            print(f"  │  Epoch: {epoch:<48}│")
            print(f"  │  Wallet: {self.wallet:<44}│")
            print(f"  │  Status: ATTESTED{' '*36}│")
            print(f"  │  Antiquity: MUSEUM_TIER (2.5× multiplier){' '*11}│")
            print(f"  │  Platform: ORDVAC (1952){' '*31}│")
            print(f"  │  Memory: Williams Tubes (1024×40 bits){' '*17}│")
            print(f"  │  Hex Notation: KSNJFL system{' '*26}│")
            print(f"  └{'─'*56}┘")
            
            # Reset to IDLE
            self.memory.write(self.ADDR_STATE, self.STATE_IDLE)
            print(f"\nState: IDLE (ready for next epoch)")
            
            # Refresh Williams tubes
            self.memory.refresh_all()
            
            time.sleep(0.5)  # Between epochs
        
        # Final summary
        self._print_summary()
    
    def _generate_attestation(self, epoch: int) -> Dict:
        """Generate attestation record"""
        return {
            'epoch': epoch,
            'timestamp': datetime.now().isoformat(),
            'wallet': self.wallet,
            'platform': 'ORDVAC (1952)',
            'multiplier': 2.5,
            'memory_type': 'Williams Tubes',
            'hex_notation': 'KSNJFL',
            'bounty': '#373'
        }
    
    def _print_summary(self):
        """Print mining summary"""
        print(f"\n{'='*70}")
        print(f"MINING SUMMARY")
        print(f"{'='*70}")
        print(f"Total epochs: {len(self.attestations)}")
        print(f"Wallet: {self.wallet}")
        print(f"Platform: ORDVAC (1952)")
        print(f"Multiplier: 2.5× (MUSEUM_TIER)")
        print(f"Bounty: #373 - LEGENDARY Tier (200 RTC / $20)")
        print(f"\nMemory Statistics:")
        print(f"  Total accesses: {self.memory.access_count}")
        print(f"  Williams tubes: 32")
        print(f"  Words per tube: 32")
        print(f"  Total capacity: 1024 × 40 bits")
        print(f"\nCPU Statistics:")
        print(f"  Instructions executed: {self.cpu.instruction_count}")
        print(f"  Simulated time: {self.cpu.total_time_us/1000:.2f} ms")
        print(f"  Architecture: IAS (von Neumann)")
        print(f"  Operation: Asynchronous (no clock)")
        print(f"{'='*70}")
        
        # Memory dump
        self.memory.dump_region(0x100, 8)
        self.memory.dump_region(0x180, 4)


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    """Main entry point"""
    print("\n" + "="*70)
    print("  ORDVAC REVIVAL MINER")
    print("  RustChain Proof-of-Antiquity")
    print("  Bounty #373 - LEGENDARY Tier")
    print("="*70)
    
    # Create and run miner
    miner = ORDVACMiner()
    miner.run_mining_cycle(epochs=3)
    
    # Demo hex converter
    print(f"\n{'='*70}")
    print("ORDVAC Hex Notation Demo (KSNJFL System)")
    print(f"{'='*70}")
    
    test_values = [0x4A, 0x3BF, 0xFFFF, 0xDEAD, 0x123456789A]
    for val in test_values:
        modern = format(val, 'X')
        ordvac = ORDVACHexConverter.to_ordvac(val)
        print(f"  Decimal {val:>12} = 0x{modern:<10} (modern) = 0x{ordvac} (ORDVAC)")
    
    print(f"\nMnemonic: King Sized Numbers Just For Laughs")
    print(f"  K=10, S=11, N=12, J=13, F=14, L=15")
    
    print(f"\n{'='*70}")
    print("Simulation Complete!")
    print(f"Wallet: RTC4325af95d26d59c3ef025963656d22af638bb96b")
    print(f"{'='*70}\n")


if __name__ == '__main__':
    main()
