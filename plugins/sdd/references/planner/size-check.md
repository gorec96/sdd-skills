# Size check — the ARCHITECTURE.md draft

**Consult this file when**: `planner.md` §7 has written `.ai/features/{feature}/ARCHITECTURE.md`, and again after every trim. The caps are counted, not estimated.

```bash
awk '/^## /{s=""} /^### /{s=($0 ~ /^### Task /)?$0:""; x=0; next} /^\*\*/{x=($0 ~ /^\*\*Watch out for/)} s!="" && !x{w[s]+=NF} s!="" && x && /^- / && NF>41{print "risk bullet", NF-1, s} END{for(k in w) if(w[k]>200) print w[k], k}' {root}/.ai/features/{feature}/ARCHITECTURE.md
```

It prints every per-task section whose map (all but `Watch out for`) is above 200 words, and every risk bullet above 40. No output → every section is within its cap.

Trim each line it prints. A section that can't lose a word without losing a file, pattern or risk the developer needs stays as is, and the closing message names it with that reason.
