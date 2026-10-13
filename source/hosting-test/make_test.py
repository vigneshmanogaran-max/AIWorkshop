"""Builds Test.html from Test.template.html with ~470 KB of filler, so the test page is about the size of workshop.html."""
import pathlib, random
here = pathlib.Path(__file__).parent
random.seed(1)
words = "lesson exercise check python gemini worker campus mentor unit agent tool memory retrieval embedding prompt schema".split()
chunks, n = [], 0
while n < 470_000:
    line = " ".join(random.choice(words) for _ in range(14)) + "\n"
    chunks.append(line); n += len(line)
filler = "".join(chunks) + "END-OF-FILLER"
t = (here / "Test.template.html").read_text()
t = t.replace("/*__FILLER__*/", filler).replace("/*__FILLER_BYTES__*/0", str(len(filler)))
(here / "Test.html").write_text(t)
print("Test.html", round(len(t) / 1024), "KB")
