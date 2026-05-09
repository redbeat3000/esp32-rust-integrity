# Project DevLog: esp32-assignment
* **📅 Date**: 2026-05-09
* **🏷️ Tags**: `#Project` `#DevLog` `#ESP32` `#Rust` `#Graphify`

---

> 🎯 **Progress Summary**
> Successfully completed a dual-mode ESP32 Rust assignment (bare-metal vs std), generated visual simulation evidence, and integrated a semantic knowledge graph using Graphify for permanent architectural memory.

### 🛠️ Execution Details & Changes
* **Git Commits**: Initialized local project structure and synchronized with the master index.
* **Core File Modifications**:
  * 📄 `part1_nostd/src/main.rs`: Implemented AtomicBool-based interrupt handling for bare-metal.
  * 📄 `part2_std/src/main.rs`: Implemented Closure-based interrupt handling via ESP-IDF service.
  * 📄 `Report.md` / `Report.pdf`: Compiled findings and embedded simulation screenshots.
  * 📄 `graphify-out/`: Built a 19-node semantic knowledge graph mapping project abstractions.
* **Technical Implementation**:
  * Used `pipx inject graphifyy openai google-generativeai` to enable semantic extraction in Graphify when global installs were blocked.
  * Configured `.agent/rules/graphify.md` to force context checks before architecture discussions.

### 🚨 Troubleshooting
> 🐛 **Problem Encountered**: Graphify semantic extraction failed due to missing `openai` package in its isolated venv.
> 💡 **Solution**: Used `pipx inject` to target the specific hidden virtual environment of the tool.

### ⏭️ Next Steps
- [ ] Implement a `graphify watch` background task for live updates.
- [ ] Sync project artifacts to the main GitHub portfolio.
- [ ] Explore Graphify's "path-finding" to optimize the cross-module communication in Part 2.
