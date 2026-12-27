from pathlib import Path

p = Path(r"D:\ace\falcon\manuscript\main.tex")
s = p.read_text(encoding="utf-8")
start = s.index("\\subsection{Preliminary Main Results (Training-Split)}")
end = s.index("\\subsection{Measurement Definitions and Fairness Caveats}")
new = Path(r"D:\ace\falcon\manuscript\_new_results_block.tex").read_text(encoding="utf-8")
s2 = s[:start] + new.strip() + "\n\n" + s[end:]
p.write_text(s2, encoding="utf-8")
print("spliced:", len(s), "->", len(s2))
print("old block chars:", end - start, "new chars:", len(new))