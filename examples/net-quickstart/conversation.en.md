# Conversation

A reconstructed conversation showing how this example was produced. The material is two pages of transport-layer notes written for this project (`input/net-tcp-notes.md`), not real course slides.

---

**Student** (attaches `net-tcp-notes.md`)

> Next week I need to write a small file transfer program using sockets. What should I understand from this chapter?

**EzStudy**

1. Reads the notes page by page (`extract_slides.py`): two pages → `extracted.md`.
2. Diagnoses the goal as using the material next week, with no exam, so it does not ask about timing again. Chooses the **quick start** route.
3. Builds a knowledge tree with page references (`knowledge-tree.json`), checks it and draws the map (`knowledge-map.html`).
4. Works backward from the goals: TIME_WAIT (which can arise when restarting the program) and the send window (how much can be sent at once). Studies their prerequisites first (`quick-plan.md`, flowchart `visuals/quick-path.png`).
5. Draws a connection lifecycle sequence diagram (`visuals/tcp-lifecycle.png`) and a comparison of flow control and congestion control (`visuals/compare.html`).
6. Writes a minimal example that runs only locally (`demo_tcp.py`), runs it and pastes its output into the notes.
7. Replies with quick-start notes ([`quick.md`](quick.md)) and asks whether to export PDF or Word.

**Student**

> PDF

**EzStudy**

Exports with `export_notes.py`: [`quick-notes.pdf`](quick-notes.pdf).

**Student**

> Is SO_REUSEADDR in your notes?

**EzStudy**

> No, the notes do not cover it, so I marked it as a supplement to verify. It is a socket option that lets a server bind to the same port again when an old connection is still in TIME_WAIT. You can check the socket documentation for your language, such as Python's `socket` module.
