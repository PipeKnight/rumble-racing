"""Find the vector programs in the player's own boot program, so that the setup compiles them before the game needs them.

The game keeps its vector code unpacked in the boot program, as the upload commands (VIF MPG) that it later sends to the vector unit. The setup
plays only one race, and other scenes start other programs. A program can start at the head of an uploaded module and behind every end, stop, jump
and call: there the game goes on with the next start command, enters through a table of jumps, or comes back from a routine. It can also start at
every place whose address the code puts into a register for a jump, and behind every XGKICK: games continue there with the next part of a shape. Places that only a branch of the same program reaches are part of that program. No address is written down here, so other versions of the disc work as well.

The method is the one of my TOCA Race Driver ports, with a shorter list of places."""
import struct

MEMORY = 16384  # bytes of code memory of vector unit 1
JUMPS = (0x20, 0x21, 0x24, 0x25)  # B, BAL, JR, JALR


def upload(program, at):
    """Where the upload command at this offset puts its code, the code's offset and its size; None if there is no such command."""
    if at + 4 > len(program):
        return None
    word, = struct.unpack_from("<I", program, at)
    size, to = (word >> 16 & 255 or 256) * 8, (word & 0xFFFF) * 8
    return (to, at + 4, size) if word >> 24 & 127 == 0x4A and to + size <= MEMORY and at + 4 + size <= len(program) else None


def looks_like_code(code):
    """Data can look like an upload command. In vector code many instruction pairs do nothing in one half."""
    idle = sum(low in (0x8000033C, 0x80000000) or up & 0x7FFFFFF == 0x2FF for low, up in struct.iter_unpack("<II", code))
    return idle > len(code) // 8 * .08


def modules(program):
    """Address in the vector unit and code of every module: upload commands that follow each other without a gap."""
    at = 4  # the code is aligned to 8 bytes, so its command lies 4 bytes before that
    while at + 4 <= len(program):  # the size of a file need not be a multiple of four
        if program[at + 3] & 127 != 0x4A or not (part := upload(program, at)):
            at += 8
            continue
        start, code = part[0], b""
        while part and part[0] == start + len(code):
            code += program[part[1]:part[1] + part[2]]
            at = part[1] + part[2]
            while program[at:at + 4] == bytes(4) and at & 7 != 4:  # a command that does nothing, up to the next aligned place
                at += 4
            part = upload(program, at)
        at += (4 - at) % 8
        if looks_like_code(code):
            yield start, code


def starts(start, code):
    """The places of a module where a program can start."""
    found = {start}
    pairs = list(struct.iter_unpack("<II", code))
    lower = [low for low, up in pairs if not up >> 31]  # with bit 31 the lower half is a number
    registers = {low >> 11 & 31 for low in lower if low >> 25 in (0x24, 0x25)}  # those that hold the place of a jump
    for low in lower:
        place = (low >> 10 & 0x7800 | low & 0x7FF) * 8  # counted from the start of the memory, not of the module
        if low >> 25 == 8 and not low >> 11 & 31 and low >> 16 & 31 in registers and start <= place < start + len(code):  # IADDIU from VI00
            found.add(place)
    for i, (low, up) in enumerate(pairs):
        jump = not up >> 31 and low >> 25 in JUMPS
        if (jump or up >> 30 & 1) and (i + 2) * 8 < len(code):  # behind the instruction that still runs
            found.add(start + (i + 2) * 8)
        if not up >> 31 and low & 0xFE0007FF == 0x800006FC and (i + 1) * 8 < len(code):  # XGKICK, the packet is on its way
            found.add(start + (i + 1) * 8)
        if up >> 27 & 3 and (i + 1) * 8 < len(code):  # a stop with the D or T bit: the game goes on at the next instruction
            found.add(start + (i + 1) * 8)
    return sorted(found | late_returns(start, pairs))


def late_returns(start, pairs):
    """A routine can add a number to the address it returns to (IADD), to skip some instructions of its caller: where its callers go on then."""
    links, constants, found = [], {}, set()
    for i, (low, up) in enumerate(pairs):
        if up >> 31:
            continue
        here, to, source = start + i * 8, low >> 16 & 31, low >> 11 & 31
        if low >> 25 == 0x21:  # BAL: register, routine, where it returns to
            links.append((to, here + 8 + ((low & 0x7FF) - ((low & 0x400) << 1)) * 8, here + 16))
        elif low >> 25 == 8 and not source:  # IADDIU from VI00
            constants.setdefault(to, set()).add(low >> 10 & 0x7800 | low & 0x7FF)
        elif low & 0xFE00003F == 0x80000032 and not source:  # IADDI from VI00
            constants.setdefault(to, set()).add((low >> 6 & 31) - ((low >> 6 & 16) << 1))
    for i, (low, up) in enumerate(pairs):
        if up >> 31 or low & 0xFE00003F != 0x80000030:  # IADD
            continue
        sum_, one, other = low >> 6 & 31, low >> 11 & 31, low >> 16 & 31
        for number in {other} if sum_ == one else {one} if sum_ == other else ():
            routine = max((place for register, place, _ in links if register == sum_ and place <= start + i * 8), default=None)
            found |= {back + n * 8 for register, place, back in links if register == sum_ and place == routine for n in constants.get(number, ())}
    return {place for place in found if start <= place < start + len(pairs) * 8}


def images(program):
    """Name and content of a file for each start: the code memory with the module in it, as the runner takes them from PS2_VU_PREPARE."""
    for number, (start, code) in enumerate(modules(program)):
        memory = bytearray(MEMORY)
        memory[start:start + len(code)] = code
        for place in starts(start, code):
            yield f"{number}_{place:04X}.bin", bytes(memory)
