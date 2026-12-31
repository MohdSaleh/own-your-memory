---
name: capture-memory
description: The owner shares a durable fact, preference, decision or project update worth keeping.
---

# Capture new memory safely

Trigger: The owner shares a durable fact, preference, decision or project update worth keeping.
Tools: search, memory_prepare_ingest, memory_submit_extraction, memory_verify_ingest, memory_commit_ingest
Scopes: memory:read, memory:write

1. Search first for duplicates/contradictions; update the existing entity ID instead of creating a near-duplicate.
2. Ask before writing unless the owner has approved the plan in this chat.
3. memory_prepare_ingest with the exact source text, correct domain (personal vs work), approval_state=proposed unless the owner approved it.
4. Extract entities in upstream Substrate categories with full source-unit coverage; every unit extracted or explicitly excluded with reason.
5. Submit, verify separately (unsupported additions, omissions, wrong domain, secrets), then commit.
6. Never store passwords, API keys, OTPs, card/government IDs or salary history. Inferred preferences stay Proposed until the owner confirms.
7. Report created/updated entity IDs.
