**Diagnosis**: you need to *use* joins within a week, so I recommend the **quick-start route**: the shortest path to writing correct joins, then a minimal example you can run. If this is also for an exam later, tell me and I'll add a review plan.

**Sources**: you didn't attach course material, so everything below is general SQL knowledge, marked **Supplement · verify**. Check it against your course notes or your database's documentation, and send me your slides if you have them.

## Path (about 2 hours in total)

| Step | What | Needs first |
|---|---|---|
| 1 | Primary and foreign keys (Supplement · verify) | — |
| 2 | INNER JOIN (Supplement · verify) | 1 |
| 3 | **LEFT JOIN** (Supplement · verify) | 2 |
| 4 | **Join pitfalls** (Supplement · verify) | 3 |

## 1. Keys
A foreign key column (`submissions.student_id`) holds the primary key of a row in another table (`students.id`). A join puts the two rows side by side where those values match.

## 2–3. INNER JOIN vs LEFT JOIN

```mermaid
flowchart LR
  S["students<br/>Ana · Ben · Chen"] -->|"ON sub.student_id = s.id"| J{"match?"}
  J -->|"yes"| R1["row in both INNER and LEFT"]
  J -->|"no match (Ben)"| R2["only in LEFT JOIN, with NULLs"]
```

Run this in any SQLite (I ran it to get the outputs below):

```sql
CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE submissions (id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(id), task TEXT);
INSERT INTO students VALUES (1, 'Ana'), (2, 'Ben'), (3, 'Chen');
INSERT INTO submissions VALUES (10, 1, 'report'), (11, 1, 'slides'), (12, 3, 'report');

SELECT s.name, sub.task
FROM students s
INNER JOIN submissions sub ON sub.student_id = s.id;

SELECT s.name, sub.task
FROM students s
LEFT JOIN submissions sub ON sub.student_id = s.id;
```

| INNER JOIN | | LEFT JOIN | |
|---|---|---|---|
| Ana | report | Ana | report |
| Ana | slides | Ana | slides |
| Chen | report | Ben | NULL |
| | | Chen | report |

- **INNER JOIN**: only students who have a submission. Ben disappears.
- **LEFT JOIN**: every student; Ben appears with NULL because he has no submission. Use it for questions like "all students, including those who submitted nothing".

## 4. Two pitfalls
1. **Forgetting `ON`** (or joining on the wrong column) pairs every row with every row.
2. **Filtering the right table in `WHERE`** silently turns a LEFT JOIN into an inner one:

```sql
-- Ben disappears: WHERE removes rows where sub.task is NULL
... LEFT JOIN submissions sub ON sub.student_id = s.id WHERE sub.task = 'report';
-- Ben stays (task NULL): the condition is part of the match
... LEFT JOIN submissions sub ON sub.student_id = s.id AND sub.task = 'report';
```
Actual results: the first returns Ana and Chen; the second returns Ana, Ben (NULL) and Chen.

## Check yourself
1. Which join lists every student with how many tasks they submitted, including zero?
2. Why does `WHERE sub.task = 'report'` drop Ben?

<details><summary>Answers</summary>

1. A LEFT JOIN from `students`, with `COUNT(sub.id)` and `GROUP BY s.id` (COUNT of a column skips NULLs, so Ben gets 0).
2. For Ben, `sub.task` is NULL, and `NULL = 'report'` is not true, so WHERE removes the row.

</details>

## Glossary
- **Primary key**: the column that identifies a row (`students.id`).
- **Foreign key**: a column holding another table's primary key (`submissions.student_id`).
- **NULL**: "no value"; any comparison with NULL is not true.
- **Cartesian product**: every row paired with every row, what you get without a join condition.

For your group project, write the queries yourself and send them to me: I'll check them and point out the first problem, rather than write the project code for you.
