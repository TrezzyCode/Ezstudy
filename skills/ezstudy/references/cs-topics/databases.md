# Databases

| Topic | Common question types | Best template | Notes |
|---|---|---|---|
| ER modelling: entities, relationships, cardinality, weak entities | design | Mermaid `erDiagram` | Cardinality notation differs between courses (crow's foot vs Chen); follow the course. |
| ER to relational schema mapping | design | step table (each ER element → table) | |
| Relational algebra | calculation, trace | step table (intermediate relation after each operator) | Evaluate inside out; show each intermediate result. |
| SQL queries: joins, grouping, subqueries | trace, design | step table of intermediate results; run the query when a database is available | Predict the result table; NULL handling is the usual trap. |
| Functional dependencies, closure, candidate keys | calculation | step table (attribute closure per step) | |
| Normalization: 1NF, 2NF, 3NF, BCNF, decomposition | calculation, design | step table; comparison table of normal forms | Check lossless join and dependency preservation explicitly. |
| Indexing: B+ trees, hashing | trace, calculation | custom steps per insert/split | Node order (max keys) definitions vary; state the one used. |
| Query processing and optimization | concept, calculation | flowchart of the query plan | Cost estimates in block accesses. |
| Transactions and ACID | concept | comparison table | |
| Concurrency control: serializability, 2PL, timestamps | trace, calculation | step table of the schedule; precedence graph (Mermaid flowchart) | A cycle in the precedence graph means not conflict-serializable. |
| Recovery: logging, undo/redo, checkpoints | trace | step table of the log | |
