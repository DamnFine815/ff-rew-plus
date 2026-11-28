"""Bounded interpretation of the real Thumb display bytes, no device access.

This models only the instructions reached by these four label paths. It is
not a decoder, player, cache or hardware emulator. Expected digits come from
the requested five-stage order, independent of the dispatcher constants.
"""
import struct


def patched_reader(read, contract):
    def result(address, size):
        raw = bytearray(read(address, size))
        for patch in contract['patches']:
            start = patch['address']; data = bytes.fromhex(patch['patched'])
            lo = max(address, start); hi = min(address+size, start+len(data))
            if lo < hi: raw[lo-address:hi-address] = data[lo-start:hi-start]
        return bytes(raw)
    return result


def thumb_expand(imm):
    if imm >> 10 == 0:
        byte = imm & 255; kind = imm >> 8
        return (byte, byte*0x00010001, byte*0x01000100, byte*0x01010101)[kind]
    value = 0x80 | (imm & 127); rotate = (imm >> 7) & 31
    return ((value >> rotate) | (value << (32-rotate))) & 0xffffffff


def label(read, contract, route, code, language, remap=None):
    regs = [0x12345678]*16; regs[3] = code; regs[4] = 0x4000
    pc = route['entry']; zero = False; carry = False; predicates = []
    aliases = contract['gui']['five_remap'] if remap is None else remap
    slots = {}
    for group, ids in contract['gui']['groups'].items():
        for digit, number in enumerate(ids, 1):
            key = group+str(digit); source = aliases.get(key, key)
            slots[contract['gui']['text_base']+(number*12+language)*4] = 0x50000000+int(source[-1])*16

    def memory(address, size):
        if address == 0x4000+20 and size == 4: return struct.pack('<I', language)
        if address == 0x134ca00 and size == 1: return bytes([language])
        if address in slots and size == 4: return struct.pack('<I', slots[address])
        return read(address, size)

    def word(address): return struct.unpack('<I', memory(address, 4))[0]
    def signed(value, bits): return value-(1 << bits) if value & (1 << (bits-1)) else value

    for _ in range(40):
        if pc == route['exit']:
            pointer = regs[route['output_register']]
            assert 0x50000010 <= pointer <= 0x50000050 and pointer % 16 == 0, (route['name'], code, hex(pointer))
            return (pointer-0x50000000)//16
        half = struct.unpack('<H', read(pc, 2))[0]
        wide = (half >> 11) in (0b11101, 0b11110, 0b11111)
        size = 4 if wide else 2; next_pc = pc+size
        in_it = bool(predicates)
        if in_it and not predicates.pop(0): pc = next_pc; continue
        if half & 0xf800 == 0x2800:
            value = regs[(half >> 8) & 7]; imm = half & 255
            zero = value == imm; carry = value >= imm
        elif half & 0xf000 == 0xd000:
            condition = (half >> 8) & 15
            assert condition in (0, 8)
            if zero if condition == 0 else carry and not zero:
                next_pc = pc+4+2*signed(half & 255, 8)
        elif half & 0xf800 == 0xe000:
            next_pc = pc+4+2*signed(half & 2047, 11)
        elif half == 0xe8df:
            assert read(pc+2, 2) == b'\x03\xf0'
            next_pc = pc+4+2*read(pc+4+regs[3], 1)[0]
        elif half & 0xf800 == 0x4800:
            regs[(half >> 8) & 7] = word(((pc+4) & ~3)+4*(half & 255))
        elif half & 0xf800 == 0x7800:
            regs[half & 7] = memory(regs[(half >> 3) & 7]+((half >> 6) & 31), 1)[0]
        elif half & 0xf800 == 0x6800:
            regs[half & 7] = word(regs[(half >> 3) & 7]+4*((half >> 6) & 31))
        elif half & 0xfbe0 == 0xf100:
            second = struct.unpack('<H', read(pc+2, 2))[0]
            imm = (((half >> 10) & 1) << 11) | (((second >> 12) & 7) << 8) | (second & 255)
            assert half & 0x10 == 0  # ADD.W, no flag update before ITE.
            regs[(second >> 8) & 15] = (regs[half & 15]+thumb_expand(imm)) & 0xffffffff
        elif half == 0xbf0c:
            assert not in_it
            predicates = [zero, not zero]
        elif half & 0xf800 == 0x3000:
            reg = (half >> 8) & 7; value = regs[reg]+(half & 255)
            regs[reg] = value & 0xffffffff
            if not in_it: zero = regs[reg] == 0; carry = value > 0xffffffff
        elif half & 0xfff0 == 0xf850:
            second = struct.unpack('<H', read(pc+2, 2))[0]
            assert second & 0x0fc0 == 0
            regs[(second >> 12) & 15] = word(regs[half & 15]+(regs[second & 15] << ((second >> 4) & 3)))
        elif half != 0xbf00:
            raise AssertionError(('Unmodelled display instruction', hex(pc), hex(half)))
        pc = next_pc
    raise AssertionError(('Display path did not converge', route['name'], code))


def verify(read, contract):
    patched = patched_reader(read, contract); cases = 0
    for route in contract['display_routes']:
        for language in range(12):
            for digit, code in enumerate((7, 8, 11, 15, 16), 1):
                actual = label(patched, contract, route, code, language)
                assert actual == digit, (route['name'], code, language, actual, digit)
                cases += 1
    return cases
