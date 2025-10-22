encodeMap = {
    "Empty":        "00",
    "Half-full":    "01",
    "Full":         "10",
    "Overflow":     "11"
}

decodeMap = {v: k for k, v in encodeMap.items()}

def encode_signals(signals):
    return ''.join(encodeMap[s] for s in signals)

def hamming_encode_block(data4):
    d = [int(b) for b in data4]
   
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

def hamming_encode(data_bits):
    pad = (-len(data_bits)) % 4
    data_bits_padded = data_bits + '0'*pad
    blocks = [data_bits_padded[i:i+4] for i in range(0, len(data_bits_padded), 4)]
    encoded = ''.join(hamming_encode_block(b) for b in blocks)
    return encoded, pad

def flip_bit(bitstring, index):
    if index < 0 or index >= len(bitstring):
        return bitstring
    lst = list(bitstring)
    lst[index] = '1' if lst[index] == '0' else '0'
    return ''.join(lst)

def hamming_decode_block(code7):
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

def hamming_decode(encoded_bits, original_data_bits_len):
    blocks = [encoded_bits[i:i+7] for i in range(0, len(encoded_bits), 7)]
    data_bits = ''.join(hamming_decode_block(b) for b in blocks)
    return data_bits[:original_data_bits_len]

def bits_to_signals(data_bits, signal_count):
    signals = []
    for i in range(0, signal_count*2, 2):
        bits = data_bits[i:i+2]
        signals.append(decodeMap.get(bits, "UNKNOWN"))
    return signals

    
signals = ["Empty", "Half-full", "Full", "Overflow"] 
raw = encode_signals(signals)
encoded, pad = hamming_encode(raw)
print("Raw data bits:    ", raw)
print("Hamming encoded:  ", encoded)


corrupted = flip_bit(encoded, 3)
print("Corrupted (idx3): ", corrupted)

# decode & correct
corrected_data_bits = hamming_decode(corrupted, len(raw))
decoded_signals = bits_to_signals(corrected_data_bits, len(signals))
print("Corrected bits:   ", corrected_data_bits)
print("Decoded signals:  ", decoded_signals)

bin_id_map = {
    "00": "BinA",
    "01": "BinB",
    "10": "BinC",
    "11": "BinD"
}
bin_name_to_bits = {v: k for k, v in bin_id_map.items()}

def make_packet(bin_name, status):
    id_bits = bin_name_to_bits.get(bin_name, "00")
    status_bits = encodeMap.get(status, "00")
    return id_bits + status_bits

def decode_packet(packet):
    id_bits = packet[:2]
    status_bits = packet[2:]
    bin_name = bin_id_map.get(id_bits, "Unknown")
    status = decodeMap.get(status_bits, "Unknown")

    action = None
    if status == "Overflow":
        action = "SERVICE IMMEDIATELY"
    if status == "Full":
        action = "Schedule pickup today"
    if status == "Half-full":
        action = "Monitor - no immediate action"
    if status == "Empty":
        action = "No action"

    return bin_name, status, action


bin_names = ["BinA", "BinB", "BinC", "BinD"]
packets = [make_packet(bn, st) for bn, st in zip(bin_names, signals)]

print("Packets (2-bit id + 2-bit status):", packets)


decoded = [decode_packet(p) for p in packets]
print("Decoded status for each bin:")
for bn, st, act in decoded:
    print(bn, "->", st, "|", act)


schedule = []
# first add overflow bins
for bn, st, act in decoded:
    if st == "Overflow":
        schedule.append((bn, st, act))
# then full bins
for bn, st, act in decoded:
    if st == "Full":
        schedule.append((bn, st, act))
# then half-full bins
for bn, st, act in decoded:
    if st == "Half-full":
        schedule.append((bn, st, act))
#finally empty bins
for bn, st, act in decoded:
    if st == "Empty":
        schedule.append((bn, st, act))


print("Service schedule (priority order):")
for item in schedule:
    print(item[0], "-", item[1], ":", item[2])
