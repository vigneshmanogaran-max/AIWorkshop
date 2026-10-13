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
    # TODO 1: if overlap is not smaller than size, raise ValueError
    #         (the window would never move forward).
    # TODO 2: split into words; step forward by (size - overlap) words each time.
    # TODO 3: stop once a chunk reaches the last word (no tiny leftover chunks
    #         that only repeat the overlap). Empty text gives [].
    return [text]


print(chunk("a b c d e f g", size=4, overlap=1))
print(chunk("one two three four five six seven eight nine ten", size=4, overlap=2))
