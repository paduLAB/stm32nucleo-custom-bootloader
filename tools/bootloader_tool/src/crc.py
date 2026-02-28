CRC_PRESETS = {
    "CRC-16-ANSI": {
        "polynomial": 0x8005,
        "init_value": 0x0000,
        "xor_out": 0x0000,
        "reflect_in": True,
        "reflect_out": True,
    },
    "CRC-16-MODBUS": {
        "polynomial": 0x8005,
        "init_value": 0xFFFF,
        "xor_out": 0x0000,
        "reflect_in": True,
        "reflect_out": True,
    },
    "CRC-16-CCITT-FALSE": {
        "polynomial": 0x1021,
        "init_value": 0xFFFF,
        "xor_out": 0x0000,
        "reflect_in": False,
        "reflect_out": False,
    },
    "CRC-16-XMODEM": {
        "polynomial": 0x1021,
        "init_value": 0x0000,
        "xor_out": 0x0000,
        "reflect_in": False,
        "reflect_out": False,
    },
}

def crc16_with_preset(data: bytes, preset: str):
    """Compute CRC-16 using a standard preset. Example: crc16_with_preset(b'\x01\x02\x03\x04', 'CRC-16-MODBUS')"""
    params = CRC_PRESETS[preset]
    return crc16(data, **params)

def crc16(data: bytes, polynomial=0x8005, init_value=0xFFFF, xor_out=0x0000, reflect_in=True, reflect_out=True):
    """Generic CRC-16 with optional input/output reflection."""
    def reflect_bits(value: int, bit_count: int) -> int:
        result = 0
        for i in range(bit_count):
            if value & (1 << i):
                result |= 1 << (bit_count - 1 - i)
        return result

    if reflect_in:
        data = bytes(reflect_bits(b, 8) for b in data)

    table = [0] * 256
    for i in range(256):
        crc = i << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ polynomial
            else:
                crc <<= 1
            crc &= 0xFFFF
        table[i] = crc

    crc = init_value
    for byte in data:
        index = ((crc >> 8) ^ byte) & 0xFF
        crc = ((crc << 8) ^ table[index]) & 0xFFFF

    if reflect_out:
        crc = reflect_bits(crc, 16)
        
    crc ^= xor_out

    return crc & 0xFFFF
