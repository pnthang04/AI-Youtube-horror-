"""Writes a 5-minute test transcript with three topics separated by long pauses."""
import sys

def ts(t):
    return f"00:{t // 60:02d}:{t % 60:02d},000"

t, out = 0, []
for i in range(90):
    topic = ("river water boat", "village shrine offering", "night voice warning")[i // 30]
    out.append(f"{i + 1}\n{ts(t)} --> {ts(t + 2)}\nThe {topic} story continues quietly.\n")
    t += 9 if i % 30 == 29 else 3
open(sys.argv[1], "w", encoding="ascii").write("\n".join(out))
