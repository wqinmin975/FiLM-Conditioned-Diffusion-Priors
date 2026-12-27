from pathlib import Path

p = Path(r"D:\ace\falcon\manuscript\main.tex")
s = p.read_text(encoding="utf-8")
start = s.index("\\subsection{Pillar-3: Hybrid-Action Coupling Diagnostics and Negative Result}")
end = s.index("\\subsection{Evidence Status Summary}")
new = Path(r"D:\ace\falcon\manuscript\_new_p3_block.tex").read_text(encoding="utf-8")
s2 = s[:start] + new.strip() + "\n\n" + s[end:]
p.write_text(s2, encoding="utf-8")
print("spliced:", len(s), "->", len(s2))