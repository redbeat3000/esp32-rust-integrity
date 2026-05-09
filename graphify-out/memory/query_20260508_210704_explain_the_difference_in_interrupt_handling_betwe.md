---
type: "query"
date: "2026-05-08T21:07:04.729281+00:00"
question: "Explain the difference in interrupt handling between part 1 and part 2"
contributor: "graphify"
source_nodes: ["Part 1: no_std Bare-Metal Implementation", "Part 2: STD Implementation Using ESP-IDF", "AtomicBool"]
---

# Q: Explain the difference in interrupt handling between part 1 and part 2

## Answer

Part 1 (no_std) uses bare-metal interrupt handlers with AtomicBool for synchronization. Part 2 (std) utilizes the ESP-IDF GPIO ISR service and registers closures via button.subscribe(). Both share AtomicBool for cross-module signaling.

## Source Nodes

- Part 1: no_std Bare-Metal Implementation
- Part 2: STD Implementation Using ESP-IDF
- AtomicBool