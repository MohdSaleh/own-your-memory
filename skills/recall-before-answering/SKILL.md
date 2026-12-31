---
name: recall-before-answering
description: Any question about the owner, their projects, preferences, decisions or history.
---

# Recall before answering

Trigger: Any question about the owner, their projects, preferences, decisions or history.
Tools: memory_context_pack, search, fetch, memory_traverse
Scopes: memory:read

1. Call memory_context_pack with the user's objective (personal domain unless work is clearly relevant and authorised).
2. Cite entity IDs for every memory-backed claim.
3. Distinguish Confirmed from Proposed/Hypothesis; flag stale or conflicting entities instead of picking silently.
4. If nothing relevant returns, say memory has no record — never invent a memory.
5. Answer in the owner's preferred style if recorded; otherwise short and plain.
