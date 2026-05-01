"""
Huffman Code with Fibonacci Numbers - GROUP I (CORRECTED)
========================================================
- Deterministic (no randomness)
- Correct theoretical pair frequencies
- Proper comparison of compression ratios
"""

import heapq
import math

# ─────────────────────────────────────────────
# 1. HUFFMAN TREE IMPLEMENTATION
# ─────────────────────────────────────────────

class HuffmanNode:
    def __init__(self, symbol, freq):
        self.symbol = symbol
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        if self.freq == other.freq:
            return (self.symbol or "") < (other.symbol or "")
        return self.freq < other.freq


def build_huffman_tree(freq_dict):
    heap = [HuffmanNode(sym, freq) for sym, freq in freq_dict.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = HuffmanNode(None, left.freq + right.freq)
        merged.left = left
        merged.right = right
        heapq.heappush(heap, merged)

    return heap[0]


def generate_codes(node, prefix="", codebook=None):
    if codebook is None:
        codebook = {}
    if node.symbol is not None:
        codebook[node.symbol] = prefix if prefix else "0"
    else:
        generate_codes(node.left, prefix + "0", codebook)
        generate_codes(node.right, prefix + "1", codebook)
    return codebook


def huffman_encode(freq_dict):
    root = build_huffman_tree(freq_dict)
    return generate_codes(root)


# ─────────────────────────────────────────────
# 2. BASE FREQUENCIES (FIBONACCI)
# ─────────────────────────────────────────────

BASE_FREQ = {
    'a': 1, 'b': 1, 'c': 2, 'd': 3,
    'e': 5, 'f': 8, 'g': 13, 'h': 21
}

TOTAL = sum(BASE_FREQ.values())  # 54

# Scale to 108 symbols
SCALE = 2
FREQ = {k: v * SCALE for k, v in BASE_FREQ.items()}  # sum = 108


# ─────────────────────────────────────────────
# 3. METRICS
# ─────────────────────────────────────────────

def entropy(freq_dict):
    total = sum(freq_dict.values())
    H = 0
    for f in freq_dict.values():
        p = f / total
        if p > 0:
            H -= p * math.log2(p)
    return H


def avg_length(codebook, freq_dict):
    total = sum(freq_dict.values())
    return sum((freq_dict[s] / total) * len(codebook[s]) for s in freq_dict)


def uncoded_bits(alphabet_size):
    return math.ceil(math.log2(alphabet_size))


# ─────────────────────────────────────────────
# 4. CASE 1 – SINGLE SYMBOL
# ─────────────────────────────────────────────

def case1(freq):
    print("=" * 60)
    print("CASE 1: SINGLE SYMBOL HUFFMAN")
    print("=" * 60)

    code = huffman_encode(freq)

    print("\nSymbol | Freq | Code | Length")
    print("-" * 40)
    for s in sorted(freq, key=freq.get):
        print(f"{s:>6} | {freq[s]:>4} | {code[s]:>8} | {len(code[s])}")

    H = entropy(freq)
    L = avg_length(code, freq)
    uncoded = uncoded_bits(len(freq))  # = 3

    CR = uncoded / L

    print("\nEntropy H =", round(H, 4))
    print("Avg length L =", round(L, 4))
    print("Uncoded bits =", uncoded)
    print("Compression ratio =", round(CR, 4))

    return {
        "code": code,
        "H": H,
        "L": L,
        "uncoded": uncoded,
        "CR": CR
    }


# ─────────────────────────────────────────────
# 5. CASE 2 – BLOCK OF 2 SYMBOLS (CORRECT)
# ─────────────────────────────────────────────

def build_pair_freq(freq):
    pairs = {}
    for x in freq:
        for y in freq:
            pairs[x + y] = freq[x] * freq[y]  # theoretical
    return pairs


def case2(freq, result1):
    print("\n" + "=" * 60)
    print("CASE 2: BLOCK (2 SYMBOLS) HUFFMAN")
    print("=" * 60)

    pair_freq = build_pair_freq(freq)

    code2 = huffman_encode(pair_freq)

    H2 = entropy(pair_freq)
    L2 = avg_length(code2, pair_freq)  # per pair
    L_per_symbol = L2 / 2

    uncoded_symbol = uncoded_bits(len(freq))  # 3
    uncoded_pair = uncoded_bits(len(pair_freq))  # log2(64)=6

    CR = uncoded_symbol / L_per_symbol

    print("\nPair entropy H2 =", round(H2, 4))
    print("Avg length per pair =", round(L2, 4))
    print("Avg length per symbol =", round(L_per_symbol, 4))
    print("Compression ratio =", round(CR, 4))

    improvement = result1["L"] - L_per_symbol

    print("\nImprovement over Case 1 =", round(improvement, 4), "bits/symbol")

    return {
        "H2": H2,
        "L2": L2,
        "L_per_symbol": L_per_symbol,
        "CR": CR
    }


# ─────────────────────────────────────────────
# 6. MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":

    print("HUFFMAN CODING WITH FIBONACCI FREQUENCIES")
    print("Frequencies:", FREQ)

    r1 = case1(FREQ)
    r2 = case2(FREQ, r1)

    print("\n" + "=" * 60)
    print("FINAL COMPARISON")
    print("=" * 60)

    print("Case 1 avg bits/symbol:", round(r1["L"], 4))
    print("Case 2 avg bits/symbol:", round(r2["L_per_symbol"], 4))

    if r2["L_per_symbol"] < r1["L"]:
        print("→ Block encoding is MORE efficient")
    else:
        print("→ Single-symbol encoding is better")