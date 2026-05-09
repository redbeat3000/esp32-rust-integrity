# Graph Report - .  (2026-05-09)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 19 nodes · 17 edges · 5 communities (2 shown, 3 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 4|Community 4]]

## God Nodes (most connected - your core abstractions)
1. `Part 1: no_std Bare-Metal Implementation` - 3 edges
2. `Part 2: STD Implementation Using ESP-IDF` - 3 edges
3. `find_font()` - 2 edges
4. `generate_screenshot()` - 2 edges
5. `no_std Implementation` - 2 edges
6. `ESP32 Embedded Rust Programming Report` - 2 edges
7. `AtomicBool` - 2 edges
8. `std Implementation` - 2 edges
9. `puppeteer` - 1 edges
10. `fs` - 1 edges

## Surprising Connections (you probably didn't know these)
- `std Implementation` --semantically_similar_to--> `Part 2: STD Implementation Using ESP-IDF`  [INFERRED] [semantically similar]
  part2_explanation.md → Report.md
- `no_std Implementation` --semantically_similar_to--> `Part 1: no_std Bare-Metal Implementation`  [INFERRED] [semantically similar]
  part1_explanation.md → Report.md

## Communities (5 total, 3 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.4
Nodes (6): esp-hal crate, no_std Implementation, AtomicBool, ESP32 Embedded Rust Programming Report, Part 1: no_std Bare-Metal Implementation, Part 2: STD Implementation Using ESP-IDF

## Knowledge Gaps
- **4 isolated node(s):** `puppeteer`, `fs`, `esp-hal crate`, `esp-idf-hal crate`
  These have ≤1 connection - possible missing edges or undocumented components.
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Part 2: STD Implementation Using ESP-IDF` connect `Community 0` to `Community 4`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **What connects `puppeteer`, `fs`, `esp-hal crate` to the rest of the system?**
  _4 weakly-connected nodes found - possible documentation gaps or missing edges._