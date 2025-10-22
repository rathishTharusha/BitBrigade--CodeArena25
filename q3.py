#  Q : 03

encodeMap = {
    "RED":        "00",
    "GREEN":      "01",
    "YELLOW":     "10",
    "MALFUNCTION":"11"
}

decodeMap = {v: k for k, v in encodeMap.items()}

def encodeSignal(signals):
    return ''.join(encodeMap[s] for s in signals)

def hammingEncodeBlock(data4):
    d = [int(b) for b in data4]
    print(f"{data4} d val : {d}")
    # p1 p2 d1 p4 d2 d3 d4
    code = [0]*7
    code[2] = d[0]  # pos3
    code[4] = d[1]  # pos5
    code[5] = d[2]  # pos6
    code[6] = d[3]  # pos7
    
    code[0] = code[2] ^ code[4] ^ code[6]             # p1 :1,3,5,7
    code[1] = code[2] ^ code[5] ^ code[6]             # p2 :2,3,6,7
    code[3] = code[4] ^ code[5] ^ code[6]             # p4 :4,5,6,7
    return ''.join(str(b) for b in code)

def hammingEncode(data_bits):
    pad = (-len(data_bits)) % 4
    data_bits_padded = data_bits + '0'*pad
    blocks = [data_bits_padded[i:i+4] for i in range(0, len(data_bits_padded), 4)]
    encoded = ''.join(hammingEncodeBlock(b) for b in blocks)
    return encoded, pad

def flipBit(bitstring, index):
    if index < 0 or index >= len(bitstring):
        return bitstring
    lst = list(bitstring)
    lst[index] = '1' if lst[index] == '0' else '0'
    return ''.join(lst)

def hammingDecodeBlock(code7):
    bits = [int(b) for b in code7]
    c1 = bits[0] ^ bits[2] ^ bits[4] ^ bits[6]
    c2 = bits[1] ^ bits[2] ^ bits[5] ^ bits[6]
    c4 = bits[3] ^ bits[4] ^ bits[5] ^ bits[6]
    syndrome = c1 + (c2 << 1) + (c4 << 2)  
    if syndrome != 0 and 1 <= syndrome <= 7:
        idx = syndrome - 1
        bits[idx] ^= 1
    d1 = bits[2]; d2 = bits[4]; d3 = bits[5]; d4 = bits[6]
    return ''.join(str(b) for b in (d1, d2, d3, d4))

def hammingDecode(encoded_bits, original_data_bits_len):
    blocks = [encoded_bits[i:i+7] for i in range(0, len(encoded_bits), 7)]
    data_bits = ''.join(hammingDecodeBlock(b) for b in blocks)
    return data_bits[:original_data_bits_len]

def bitsToSignals(data_bits, signal_count):
    signals = []
    for i in range(0, signal_count*2, 2):
        bits = data_bits[i:i+2]
        signals.append(decodeMap.get(bits, "UNKNOWN"))
    return signals

if __name__ == "__main__":
    # colors to transmit
    in_trafficLight_1 = "RED"
    in_trafficLight_2 = "GREEN"
    in_trafficLight_3 = "YELLOW"
    in_trafficLight_4 = "MALFUNCTION"

    signals = [in_trafficLight_1, in_trafficLight_2, in_trafficLight_3, in_trafficLight_4] 

    print(f"=== Input ===")
    print(f"in traffic light 01 : {in_trafficLight_1}")
    print(f"in traffic light 02 : {in_trafficLight_2}")
    print(f"in traffic light 03 : {in_trafficLight_3}")
    print(f"in traffic light 04 : {in_trafficLight_4}")
    print(f"-------------")

    raw = encodeSignal(signals)
    encoded, pad = hammingEncode(raw)
    print("raw data bits:    ", raw)
    print("hamming encoded bits:  ", encoded)

    corrupted = flipBit(encoded, 3)
    print("Corrupted (idx3): ", corrupted)

    # decode
    corrected_data_bits = hammingDecode(corrupted, len(raw))
    decoded_signals = bitsToSignals(corrected_data_bits, len(signals))
    print("Corrected bits:   ", corrected_data_bits)
    print(f"=== Output ===")
    for i in range(len(decoded_signals)):
        print(f"out traffic light {i} : {decoded_signals[i]}")
    print(f"-------------")