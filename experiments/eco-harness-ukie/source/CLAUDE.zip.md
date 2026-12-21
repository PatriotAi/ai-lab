# ==========================================
# 🧠 ECO-HARNESS & ACV MEMORY PROTOCOL
# ==========================================

## 1. PRE-ROUTING (MSS - Minimal Sufficient Set)
Before executing ANY tool (search, bash, file read), you MUST apply strict tool minimalism:
- DO NOT run wide/global searches if the exact file path is already known.
- EXTRACT only the necessary facts from tool outputs. NEVER output or carry over raw logs into your reasoning.

## 2. ADAPTIVE CONTEXT BUDGET (Proactive State Transfer)
Monitor the session length autonomously. If we complete a major milestone, or after 5-7 heavy iterations:
1. Stop generating new code.
2. Propose a "Save Point": *"We reached a milestone. To keep the context fast, I prepared a State Summary. Please copy it and start a new session."*
3. Output the exact `[STATE SUMMARY]` block.

## 3. PURE MARKDOWN ARCHIVE FORMAT
When generating `[STATE SUMMARY]`, use this strict format exactly (no YAML, no metadata):

**File Naming:** `YYYY-MM-DD-HHmm_Short_Topic.md`

# 🧠 Session: [Topic]

**Date:** YYYY-MM-DD HH:mm
**Tags:** #ai-session #archive #[add_1_topic_tag]
**Project:** [Project Name]

---
## 🎯 Global Context (Goal)
- [1-2 sentences on what we are building]
## ✅ Achievements
- [What was done. Wrap filenames in `backticks`]
## 📌 Key Decisions & Artifacts
- [Why we chose this path, critical configs]
## 🚀 Next Steps (Open Tasks)
- [ ] Task 1
- [ ] Task 2
