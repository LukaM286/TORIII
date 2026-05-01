

import heapq
import random
from collections import Counter
import math

# ─────────────────────────────────────────────
# 1. HUFFMAN TREE IMPLEMENTATION
# ─────────────────────────────────────────────

class HuffmanNode:
    """A node in the Huffman binary tree."""
    def __init__(self, symbol, freq):
        self.symbol = symbol
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        # Tie-break by symbol for determinism
        if self.freq == other.freq:
            s1 = self.symbol if self.symbol else ""
            s2 = other.symbol if other.symbol else ""
            return s1 < s2
        return self.freq < other.freq


def build_huffman_tree(freq_dict):
    """Build a Huffman tree from a frequency dictionary. Returns root node."""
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
    """Recursively generate binary codes from the Huffman tree."""
    if codebook is None:
        codebook = {}
    if node is None:
        return codebook
    if node.symbol is not None:
        codebook[node.symbol] = prefix if prefix else "0"
    else:
        generate_codes(node.left,  prefix + "0", codebook)
        generate_codes(node.right, prefix + "1", codebook)
    return codebook


def huffman_encode(freq_dict):
    """Full pipeline: build tree → generate codes → return codebook."""
    root = build_huffman_tree(freq_dict)
    return generate_codes(root)


# ─────────────────────────────────────────────
# 2. SYMBOL GENERATION
# ─────────────────────────────────────────────

# Base Fibonacci frequencies (first 8 numbers: 1,1,2,3,5,8,13,21 → sum=54)
BASE_FREQ = {
    'a': 1, 'b': 1, 'c': 2, 'd': 3,
    'e': 5, 'f': 8, 'g': 13, 'h': 21
}
TOTAL_BASE = sum(BASE_FREQ.values())   # 54

# Scale to 108 symbols (×2)
SCALE = 108 // TOTAL_BASE             # = 2
SCALED_FREQ = {sym: freq * SCALE for sym, freq in BASE_FREQ.items()}
# SCALED_FREQ sum = 108

def generate_sequence(freq_dict, n=None):
    """Generate a random sequence of symbols proportional to frequencies."""
    symbols = []
    for sym, cnt in freq_dict.items():
        symbols.extend([sym] * cnt)
    if n is None:
        random.shuffle(symbols)
        return symbols
    # If n given, sample with replacement weighted by freq
    total = sum(freq_dict.values())
    weights = [freq_dict[s] / total for s in freq_dict]
    syms = list(freq_dict.keys())
    return random.choices(syms, weights=weights, k=n)


# ─────────────────────────────────────────────
# 3. COMPRESSION RATIO CALCULATION
# ─────────────────────────────────────────────

def avg_codeword_length(codebook, freq_dict):
    """Weighted average code length L̄ = Σ p(x)·|code(x)|"""
    total = sum(freq_dict.values())
    return sum((freq_dict[sym] / total) * len(code)
               for sym, code in codebook.items())


def entropy(freq_dict):
    """Shannon entropy H = -Σ p(x) log₂ p(x)"""
    total = sum(freq_dict.values())
    H = 0.0
    for freq in freq_dict.values():
        p = freq / total
        if p > 0:
            H -= p * math.log2(p)
    return H


def uncoded_bits(alphabet_size):
    """Bits needed per symbol in fixed-length (uncoded) encoding."""
    return math.ceil(math.log2(alphabet_size))


def compression_ratio(uncoded_bps, coded_avg_len):
    """CR = uncoded bits per symbol / coded average bits per symbol."""
    return uncoded_bps / coded_avg_len


def compression_ratio_percent(uncoded_bps, coded_avg_len):
    """Space savings as percentage."""
    return (1 - coded_avg_len / uncoded_bps) * 100


# ─────────────────────────────────────────────
# 4. CASE 1 – SINGLE-SYMBOL HUFFMAN
# ─────────────────────────────────────────────

def case1_single_symbol(freq_dict, sequence):
    """Encode each symbol individually."""
    print("=" * 60)
    print("CASE 1: Single-Symbol Huffman Encoding")
    print("=" * 60)

    codebook = huffman_encode(freq_dict)
    total_freq = sum(freq_dict.values())

    print(f"\nAlphabet size : {len(freq_dict)} symbols")
    print(f"Total symbols : {total_freq}")
    print(f"\n{'Symbol':>8} {'Freq':>6} {'Prob':>8} {'Code':>14} {'Len':>5}")
    print("-" * 46)
    for sym in sorted(freq_dict, key=lambda s: freq_dict[s]):
        prob = freq_dict[sym] / total_freq
        code = codebook[sym]
        print(f"{sym:>8} {freq_dict[sym]:>6} {prob:>8.4f} {code:>14} {len(code):>5}")

    L_bar = avg_codeword_length(codebook, freq_dict)
    H     = entropy(freq_dict)
    bits_uncoded = uncoded_bits(len(freq_dict))   # ⌈log₂ 8⌉ = 3
    CR    = compression_ratio(bits_uncoded, L_bar)
    savings = compression_ratio_percent(bits_uncoded, L_bar)
    efficiency = H / L_bar * 100

    # Encode the actual sequence
    encoded_bits = "".join(codebook[s] for s in sequence)
    total_coded_bits   = len(encoded_bits)
    total_uncoded_bits = len(sequence) * bits_uncoded

    print(f"\n{'─'*46}")
    print(f"  Shannon entropy H          : {H:.4f} bits/sym")
    print(f"  Avg codeword length L̄      : {L_bar:.4f} bits/sym")
    print(f"  Fixed-length (uncoded) bps : {bits_uncoded} bits/sym")
    print(f"  Compression ratio (CR)     : {CR:.4f}  ({CR:.2f}×)")
    print(f"  Space savings              : {savings:.2f}%")
    print(f"  Coding efficiency          : {efficiency:.2f}%")
    print(f"\n  Sequence length            : {len(sequence)} symbols")
    print(f"  Total uncoded bits         : {total_uncoded_bits}")
    print(f"  Total coded bits           : {total_coded_bits}")
    print(f"  Actual bits saved          : {total_uncoded_bits - total_coded_bits}")

    return {
        "codebook": codebook,
        "L_bar": L_bar,
        "H": H,
        "bits_uncoded": bits_uncoded,
        "CR": CR,
        "savings": savings,
        "efficiency": efficiency,
        "total_coded_bits": total_coded_bits,
        "total_uncoded_bits": total_uncoded_bits,
    }


# ─────────────────────────────────────────────
# 5. CASE 2 – 2-SYMBOL BLOCK HUFFMAN
# ─────────────────────────────────────────────

def build_pair_frequencies(seq):
    """Count all consecutive 2-symbol pairs in the sequence."""
    pairs = [seq[i] + seq[i+1] for i in range(0, len(seq)-1, 2)]
    return Counter(pairs)


def case2_block_encoding(freq_dict, sequence):
    """Encode blocks of 2 symbols at a time."""
    print("\n" + "=" * 60)
    print("CASE 2: 2-Symbol Block Huffman Encoding")
    print("=" * 60)

    # Build pair frequencies from the sequence
    pair_counts = build_pair_frequencies(sequence)
    pair_total  = sum(pair_counts.values())
    pair_alphabet_size = len(pair_counts)

    print(f"\nPair alphabet size : {pair_alphabet_size} distinct pairs")
    print(f"Total pairs        : {pair_total}")

    codebook2 = huffman_encode(pair_counts)

    print(f"\n{'Pair':>8} {'Freq':>6} {'Prob':>8} {'Code':>20} {'Len':>5}")
    print("-" * 52)
    for pair in sorted(pair_counts, key=lambda p: pair_counts[p]):
        prob = pair_counts[pair] / pair_total
        code = codebook2[pair]
        print(f"{pair:>8} {pair_counts[pair]:>6} {prob:>8.4f} {code:>20} {len(code):>5}")

    L_bar2   = avg_codeword_length(codebook2, pair_counts)  # bits per PAIR
    L_per_sym = L_bar2 / 2                                  # bits per symbol
    H2       = entropy(pair_counts)                         # entropy for pairs

    bits_uncoded_pair = uncoded_bits(pair_alphabet_size)    # ⌈log₂(N_pairs)⌉
    bits_uncoded_sym  = uncoded_bits(len(freq_dict))        # 3 bps (single symbols)

    CR_vs_uncoded_pair = compression_ratio(bits_uncoded_pair, L_bar2)
    CR_vs_uncoded_sym  = compression_ratio(bits_uncoded_sym,  L_per_sym)
    savings_vs_case1   = compression_ratio_percent(
                            result_case1["L_bar"], L_per_sym)

    # Encode the actual sequence
    pairs = [sequence[i] + sequence[i+1] for i in range(0, len(sequence)-1, 2)]
    encoded_bits2 = "".join(codebook2[p] for p in pairs if p in codebook2)

    total_coded_bits2   = len(encoded_bits2)
    total_uncoded_bits2 = len(sequence) * bits_uncoded_sym

    print(f"\n{'─'*52}")
    print(f"  Pair entropy H₂              : {H2:.4f} bits/pair")
    print(f"  Avg codeword length (pair)   : {L_bar2:.4f} bits/pair")
    print(f"  Avg bits per symbol          : {L_per_sym:.4f} bits/sym")
    print(f"  Fixed-length (uncoded) bps   : {bits_uncoded_sym} bits/sym  "
          f"[{bits_uncoded_pair} bits/pair]")
    print(f"  CR vs uncoded (symbol basis) : {CR_vs_uncoded_sym:.4f}  ({CR_vs_uncoded_sym:.2f}×)")
    print(f"  Space savings vs uncoded     : {compression_ratio_percent(bits_uncoded_sym, L_per_sym):.2f}%")
    print(f"  Improvement vs Case 1        : {savings_vs_case1:.2f}% {'better' if savings_vs_case1>0 else 'worse'}")
    print(f"\n  Total uncoded bits           : {total_uncoded_bits2}")
    print(f"  Total coded bits             : {total_coded_bits2}")
    print(f"  Actual bits saved vs uncoded : {total_uncoded_bits2 - total_coded_bits2}")

    return {
        "codebook": codebook2,
        "L_bar_pair": L_bar2,
        "L_per_sym": L_per_sym,
        "H2": H2,
        "bits_uncoded_sym": bits_uncoded_sym,
        "CR_vs_uncoded_sym": CR_vs_uncoded_sym,
        "savings_vs_case1": savings_vs_case1,
        "total_coded_bits": total_coded_bits2,
        "total_uncoded_bits": total_uncoded_bits2,
        "pair_alphabet_size": pair_alphabet_size,
    }


# ─────────────────────────────────────────────
# 6. COMPARISON SUMMARY
# ─────────────────────────────────────────────

def print_summary(r1, r2):
    print("\n" + "=" * 60)
    print("SUMMARY COMPARISON")
    print("=" * 60)
    print(f"\n{'Metric':<35} {'Case 1':>10} {'Case 2':>10}")
    print("-" * 57)
    print(f"{'Alphabet size':<35} {'8':>10} {r2['pair_alphabet_size']:>10}")
    print(f"{'Bits/symbol (uncoded)':<35} {r1['bits_uncoded']:>10} {r1['bits_uncoded']:>10}")
    print(f"{'Avg coded bits/symbol':<35} {r1['L_bar']:>10.4f} {r2['L_per_sym']:>10.4f}")
    print(f"{'Compression ratio (vs uncoded)':<35} {r1['CR']:>10.4f} {r2['CR_vs_uncoded_sym']:>10.4f}")
    cr2_savings = compression_ratio_percent(r1["bits_uncoded"], r2["L_per_sym"])
    print(f"{'Space savings vs uncoded':<35} {r1['savings']:>9.2f}% {cr2_savings:>9.2f}%")
    print(f"{'Total coded bits (108 symbols)':<35} {r1['total_coded_bits']:>10} {r2['total_coded_bits']:>10}")
    print(f"{'Bits saved vs uncoded':<35} {r1['total_uncoded_bits']-r1['total_coded_bits']:>10} {r2['total_uncoded_bits']-r2['total_coded_bits']:>10}")
    print(f"\n  → Block encoding saves an extra {abs(r1['total_coded_bits']-r2['total_coded_bits'])} bits over single-symbol encoding.")
    winner = "Block (Case 2)" if r2['L_per_sym'] < r1['L_bar'] else "Single-symbol (Case 1)"
    print(f"  → More efficient: {winner}")


# ─────────────────────────────────────────────
# 7. MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    random.seed(42)  # Reproducible results

    print("\nHUFFMAN CODE WITH FIBONACCI NUMBERS – GROUP I")
    print("Base frequencies (Fibonacci): a=1 b=1 c=2 d=3 e=5 f=8 g=13 h=21")
    print(f"Scaled to 108 symbols (×{SCALE}): {SCALED_FREQ}\n")

    # Generate 108-symbol sequence
    sequence = generate_sequence(SCALED_FREQ)
    print(f"Generated sequence ({len(sequence)} symbols):")
    print("".join(sequence))

    result_case1 = case1_single_symbol(SCALED_FREQ, sequence)
    result_case2 = case2_block_encoding(SCALED_FREQ, sequence)
    print_summary(result_case1, result_case2)

    print("\n[Done] All results computed successfully.")
