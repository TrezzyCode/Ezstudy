CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE submissions (id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(id), task TEXT);
INSERT INTO students VALUES (1, 'Ana'), (2, 'Ben'), (3, 'Chen');
INSERT INTO submissions VALUES (10, 1, 'report'), (11, 1, 'slides'), (12, 3, 'report');
.headers on
.mode column
SELECT s.name, sub.task FROM students s INNER JOIN submissions sub ON sub.student_id = s.id ORDER BY s.id, sub.id;
SELECT s.name, sub.task FROM students s LEFT JOIN submissions sub ON sub.student_id = s.id ORDER BY s.id, sub.id;
SELECT s.name, sub.task FROM students s LEFT JOIN submissions sub ON sub.student_id = s.id WHERE sub.task = 'report' ORDER BY s.id;
SELECT s.name, sub.task FROM students s LEFT JOIN submissions sub ON sub.student_id = s.id AND sub.task = 'report' ORDER BY s.id;
