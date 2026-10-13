"""LU7 · Exercise 1: cosine similarity, by hand.

Two vectors point the same way → 1.0. At right angles (unrelated) → 0.0.
Opposite → -1.0. Length doesn't matter, only direction.

    cosine(a, b) = (a · b) / (|a| × |b|)
    a · b  = sum of a[i] * b[i]
    |a|    = square root of the sum of a[i] squared
"""
import math


def cosine_similarity(a, b):
    """Return the cosine similarity of two equal-length lists of numbers.
    If either vector is all zeros, return 0.0 (no direction to compare)."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


print(cosine_similarity([1, 2, 3], [2, 4, 6]))   # same direction: 1.0
print(cosine_similarity([1, 0], [0, 1]))         # unrelated: 0.0
print(cosine_similarity([1, 1], [-1, -1]))       # opposite: -1.0
