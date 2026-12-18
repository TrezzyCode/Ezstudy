# Computer organization and architecture

| Topic | Common question types | Best template | Notes |
|---|---|---|---|
| Number systems, base conversion | calculation | step table | Show each division or multiplication step. |
| Integer representation: sign-magnitude, one's and two's complement, overflow | calculation | step table with bit columns | |
| Floating point (IEEE 754) | calculation | step table (sign, exponent with bias, mantissa) | Single precision: 1 + 8 + 23 bits, bias 127. |
| Boolean algebra, logic gates, K-maps | calculation, design | table; Mermaid flowchart for circuits | |
| Combinational and sequential circuits: adders, multiplexers, flip-flops | design, trace | truth table; timing table | |
| Instruction set architecture, addressing modes | concept, trace | comparison table; code trace (register values per instruction) | |
| Assembly / machine code tracing | trace | code trace with `--rows` (registers and memory as variables) | Hand-traced: check every register update twice. |
| Datapath and control (single-cycle, multi-cycle) | concept, trace | flowchart of the datapath for one instruction | |
| Pipelining: hazards, forwarding, stalls | calculation, trace | step table (instruction × cycle grid) | The cycle grid is the expected exam answer format. |
| Cache: mapping, address split, hit/miss, replacement | calculation, trace | step table (tag/index/offset per access) | Show the address bit split first. |
| Memory hierarchy, average memory access time | calculation | step table | |
| Virtual memory and TLB (with OS) | calculation | step table | |
| Performance: CPI, MIPS, Amdahl's law | calculation | step table; cheat sheet for formulas | |
