# Tokens: graphs vs direct reads

Question asked both ways: "Which 5 countries have the most Nobel laureates per million inhabitants?"

## Cost per question

| Method | Cost per question | Answer (full / partial) |
|---|---|---|
| Direct read of both Excel files (step 9) | 8.6k | Full: top 5 with all 5 numbers |
| Graph queries on both graphs (step 10) | 11.1k | Full: the same top 5 and numbers, but only after reading graph.json with a script (see below) |

Source: measure.md rows 9 and 10 (/context before and after each question).

## Build cost (one-time, graphs only)

| Graph | Measured in steps 6-7 | graphify-out/cost.json |
|---|---|---|
| Graph B (Nobel), run 1 | 55,377 tokens (subagent) | run 1: 55,377 input tokens, 2 files |
| Graph B (Nobel), run 2 | script extraction, real cost not measured | run 2: 0 tokens ("data-only rebuild; scripted extraction from nobel.xlsx, no LLM") |
| Graph A (countries) | 65.4k main session + ~59k subagent = ~124k | 59,012 input tokens, 1 file (the subagent part only) |
| **Both graphs** | **~180k (at least)** | 114,389 total logged |

The ~180k is a minimum: it leaves out the unmeasured main-session cost of building graph B (run 2). cost.json records only graphify's own extraction tokens, not the main session, so it is lower than the /context measurements.

## Break-even

There is no break-even. The graph route costs ~180k up front, and then each question costs **more** (11.1k) than a direct read (8.6k), not less. Each question adds 2.5k to the gap, so direct reads stay cheaper after every number of questions.

- After n questions, the graph route costs 180k + 11.1k × n and direct reads cost 8.6k × n.
- Even if a graph query cost 0 tokens, break-even would come only after 180k / 8.6k ≈ 21 questions.

## Why the graph queries failed

- **Population is stored as node attributes.** In graph A, population, area and population date are attributes of each country node, not nodes or edges. `graphify query` matches the question's words to node labels and walks edges, so "population by country" matched no label and returned "No matching nodes found" (0 nodes).
- **The Nobel query returned names without counts.** In graph B, "Nobel laureates by country" started at 4 countries whose names matched the question's words (Iran, Iraq, Peru, United States) and found 237 nodes in a 2-step walk. Only 52 fit in the ~2,000-token budget, and the output listed names, sources and communities but not the `laureate_count` attribute.
- So the answer came from reading both graph.json files with a script and joining `laureate_count` and `population` by country name. That is a direct file read, but of a larger file, which is why the graph route cost more than step 9.

## When would I build a graph?

I would build a graph when there are many questions about how things are connected, for example which laureates share a country, a category and a year, and the answer follows edges instead of adding up numbers. It pays off only when there are enough questions to repay a build of ~180k tokens, and when each graph query costs clearly less than reading the source files. For number questions on small, tidy tables like these two Excel files, reading the tables directly is cheaper, simpler and gives the same answer.
