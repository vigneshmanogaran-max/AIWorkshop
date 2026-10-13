ns = load(code)
f = ns["chunk"]
def run(*a, **k):
    try:
        return quiet(f, *a, **k)[0]
    except Exception as e:  # noqa: BLE001
        return f"error: {type(e).__name__}"
C.ok("The example: size=4, overlap=1", run("a b c d e f g", size=4, overlap=1) == ["a b c d", "d e f g"],
     f"Got {run('a b c d e f g', size=4, overlap=1)!r}.")
got = run("one two three four five six seven eight nine ten", size=4, overlap=2)
C.ok("size=4, overlap=2 steps two words at a time",
     got == ["one two three four", "three four five six", "five six seven eight", "seven eight nine ten"],
     f"Got {got!r}.")
C.ok("Text shorter than one chunk gives one chunk", run("just three words", size=10, overlap=2) == ["just three words"],
     f"Got {run('just three words', size=10, overlap=2)!r}.")
C.ok("Empty text gives no chunks", run("", size=5, overlap=1) == [], f"Got {run('', size=5, overlap=1)!r}.")
C.ok("Extra spaces and line breaks don't create empty words",
     run("a  b\n\nc   d", size=2, overlap=0) == ["a b", "c d"], f"Got {run('a  b' + chr(10)*2 + 'c   d', size=2, overlap=0)!r}.")
long = " ".join(f"w{i}" for i in range(103))
parts = run(long, size=40, overlap=10)
ok = isinstance(parts, list) and all(len(p.split()) <= 40 for p in parts) and parts and parts[-1].endswith("w102")
C.ok("Every chunk has at most `size` words and the last word is included", ok, f"Got {len(parts) if isinstance(parts, list) else parts} chunk(s).")
covered = set(" ".join(parts).split()) if isinstance(parts, list) else set()
C.ok("No word is lost", covered == set(long.split()), "Some words never appear in any chunk.")
C.ok("Overlap is not allowed to equal or exceed size", str(run("a b c", size=3, overlap=3)).startswith("error: ValueError"),
     "Raise ValueError when overlap >= size, or the loop never ends.")
