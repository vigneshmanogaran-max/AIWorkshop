"""LU8 · Exercise 1: chunking with overlap.

A whole handbook is too big and too vague to search; one sentence loses
context. Cut text into chunks of `size` words, where each chunk repeats the
last `overlap` words of the one before, so an idea split at a boundary is
still whole in one chunk.

Example with size=4, overlap=1:
  "a b c d e f g"  ->  ["a b c d", "d e f g"]
"""


def chunk(text, size=40, overlap=10):
    """Return a list of chunks (strings of words joined by single spaces)."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        end = start + size
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = end - overlap
    return chunks


print(chunk("a b c d e f g", size=4, overlap=1))
print(chunk("one two three four five six seven eight nine ten", size=4, overlap=2))
