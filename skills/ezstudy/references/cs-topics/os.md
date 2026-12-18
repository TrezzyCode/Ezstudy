# Operating systems

| Topic | Common question types | Best template | Notes |
|---|---|---|---|
| Process concept, process states, PCB | concept, design | state diagram (`stateDiagram-v2`) | Label every transition with its cause. Courses use 5 or 7 states (with suspended states). |
| Threads vs processes | comparison | comparison table | Rows: address space, creation cost, communication, failure isolation. |
| CPU scheduling: FCFS, SJF/SRTF, priority, RR, multilevel queues | calculation, comparison | Gantt chart (Mermaid `gantt` or text), step table, comparison table | The hand-calculation table: arrival, burst, completion, turnaround, waiting. State tie-break rules. |
| Synchronization: race conditions, critical section, mutex, semaphores, monitors | trace, concept | code trace (interleavings), sequence diagram | Show one bad interleaving step by step. |
| Classic problems: producer–consumer, readers–writers, dining philosophers | design, trace | sequence diagram, code trace | |
| Deadlock: conditions, resource-allocation graph, banker's algorithm | calculation, concept | step table (Need/Available per step), Mermaid graph for RAG | Banker's: show Work and Finish after each step; several safe sequences may exist. |
| Memory: paging, segmentation, address translation, TLB | calculation | step table | Show the bit split of the address (page number / offset) explicitly. |
| Page replacement: FIFO, LRU, OPT, clock | trace, calculation | custom `array` steps (frames per reference) | Count page faults; Belady's anomaly applies to FIFO. |
| Virtual memory, thrashing, working set | concept | flow diagram | |
| File systems: allocation methods, directories, inodes | concept, calculation | comparison table; diagram of the inode pointers | Max file size calculations from block and pointer sizes. |
| Disk scheduling: FCFS, SSTF, SCAN, C-SCAN, LOOK | calculation | step table of head positions | Direction and whether the head goes to the disk end differ between SCAN and LOOK. |
| I/O, interrupts, DMA | concept | sequence diagram | |
