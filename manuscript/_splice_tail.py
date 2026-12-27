from pathlib import Path

p = Path(r"D:\ace\falcon\manuscript\main.tex")
s = p.read_text(encoding="utf-8")
start = s.index("\\section{Validation Status and Required Follow-Up}")
end = s.index("\\section{Encoder-Side Auxiliary Classification Diagnostics}")
new = Path(r"D:\ace\falcon\manuscript\_new_tail_block.tex").read_text(encoding="utf-8")
s2 = s[:start] + new.strip() + "\n\n%=====================================================================\n\\appendices\n" + s[end:]
p.write_text(s2, encoding="utf-8")
print("spliced:", len(s), "->", len(s2))