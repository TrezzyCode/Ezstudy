# Knowledge tree format

The knowledge tree is the one structure every route and every visual is built from. Build it once; reuse it when the user switches routes.

## Contents
- Shape
- Point fields
- Rules
- Example

## Shape

```json
{
  "schema": "ezstudy.tree/1",
  "course": "Operating Systems · CPU scheduling (ch. 5)",
  "language": "en",
  "source_files": [{"id": "s1", "name": "os-scheduling.pptx", "pages": 9}],
  "chapters": [
    {"id": "c1", "title": "CPU scheduling", "topics": [
      {"id": "t1", "title": "Scheduling criteria", "points": [ { "...": "point" } ]}
    ]}
  ]
}
```

- `source_files[].id` matches the ids `extract_slides.py` gives (`s1`, `s2`, ... in the order the files were passed). Without the script, number the files in the order the user gave them.
- `language` is `zh` or `en` and sets the labels in the HTML page.
- Ids are unique across the whole tree. Use `c1`, `t1`, `p1` style ids.

## Point fields

| Field | Required | Values |
|---|---|---|
| `id`, `title` | yes | short title, in the user's language |
| `type` | yes | `definition`, `rule` (formula or rule), `algorithm` (process or algorithm), `comparison`, `example` (worked example), `code` |
| `summary` | no | one line, the thing to remember |
| `sources` | yes unless supplement | `[{"file": "s1", "pages": [2, 3]}]` |
| `supplement` | no | `true` when the point is not in the material |
| `depends_on` | no | ids of points to learn first |
| `importance` | yes | `high`, `medium`, `low` |
| `importance_basis` | yes | the signal, e.g. "p.2 notes say 'exam focus'; bold on 5 pages" |
| `exam_signal` | no | `explicit` (the material or teacher says it is examined) or `inferred` |
| `difficulty` | no | `easy`, `medium`, `hard` |
| `question_types` | no | any of `concept` (short answer), `trace` (code reading and tracing), `calculation` (hand calculation), `design` (ER, class, flow diagrams), `comparison` |
| `keywords` | no | other names for the point (abbreviations, the English or Chinese term). Used to find it in past papers, e.g. `["SJF", "最短作业优先", "SRTF"]` |

## Multiple files

Several decks, a textbook excerpt and notes often cover the same idea. Make one point per idea and list every source in `sources`. `extract_slides.py` marks a page that repeats another file's page with `duplicate_of`; cite the first copy.

## Rules

1. Cite only pages you read. A page reported as unread cannot be cited for its content.
2. A point with no page in the material is `"supplement": true` with no `sources`.
3. `explicit` needs words in the material (or from the user) that say it is examined. Everything else is `inferred`.
4. `depends_on` must not form a cycle. Keep it to real prerequisites, usually 0 to 3 per point.
5. Merge the same concept from several files into one point and cite every source.
6. Give `keywords` for every high or medium point that has an abbreviation or a second-language name; past-paper matching depends on them.
7. Aim for 5 to 30 points per chapter. A point is one thing a student can learn and be tested on.

## Example

See `examples/os-scheduling/knowledge-tree.json` in the repository for a complete tree built from a 9-slide deck.

```json
{"id": "p2", "title": "Waiting time", "type": "rule",
 "summary": "waiting = turnaround − burst",
 "sources": [{"file": "s1", "pages": [2]}], "depends_on": ["p1"],
 "importance": "high", "importance_basis": "p.2 notes: 'exam focus'", "exam_signal": "explicit",
 "difficulty": "easy", "question_types": ["calculation"], "keywords": ["等待时间"]}
```
