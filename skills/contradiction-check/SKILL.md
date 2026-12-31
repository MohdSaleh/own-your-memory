---
name: contradiction-check
description: New information conflicts with memory, or memory may be outdated.
---

# Contradiction and staleness check

Trigger: New information conflicts with memory, or memory may be outdated.
Tools: search, fetch, memory_traverse, memory_compare
Scopes: memory:read

1. Search for the conflicting entities, then call memory_compare on their IDs to see content, provenance, status, dates and difference signals side by side before answering.
2. Present both versions with IDs and dates, name which has stronger signals (Confirmed/newer) and why; the owner's current explicit instruction wins over stored memory.
3. Do not silently overwrite. Ask the owner one small question with options when the truth is theirs to confirm.
4. After they confirm, update the same entity ID (ID-preserving) via capture-memory; archive superseded material, never delete IDs.
