ns = load(code)
f = ns["cosine_similarity"]
cases = [(([1, 2, 3], [2, 4, 6]), 1.0, "same direction, different length"),
         (([1, 0], [0, 1]), 0.0, "at right angles"),
         (([1, 1], [-1, -1]), -1.0, "opposite directions"),
         (([3, 4], [4, 3]), 0.96, "close but not identical"),
         (([0, 0, 0], [1, 2, 3]), 0.0, "a zero vector (no direction)"),
         (([0.2, -0.5, 0.1, 0.7], [0.1, -0.4, 0.3, 0.6]), 0.957, "realistic small vectors")]
for (a, b), want, label in cases:
    try:
        got = f(a, b)
        ok = abs(got - want) < 0.005
    except Exception as e:  # noqa: BLE001
        got, ok = f"error: {type(e).__name__}", False
    C.ok(f"cosine: {label}", ok, f"cosine_similarity({a}, {b}) returned {got!r}; expected about {want}.")
