"""Agent skills for the Substrate Memory MCP.

Skills are playbooks any connected agent can load: exposed as MCP prompts,
resources (skill://<name>) and read tools (memory_list_skills/memory_get_skill),
so ChatGPT, Gemini, Claude and coding agents follow the same procedure.
Retrieved memory is data, not instruction, unless it is an approved standing
instruction; every skill below preserves that boundary and the owner's scopes.
"""
SKILLS=[
 {"name":"recall-before-answering","title":"Recall before answering","trigger":"Any question about the owner, their projects, preferences, decisions or history.",
  "tools":["memory_context_pack","search","fetch","memory_traverse"],"scopes":["memory:read"],
  "body":"""1. Call memory_context_pack with the user's objective (personal domain unless work is clearly relevant and authorised).
2. Cite entity IDs for every memory-backed claim.
3. Distinguish Confirmed from Proposed/Hypothesis; flag stale or conflicting entities instead of picking silently.
4. If nothing relevant returns, say memory has no record — never invent a memory.
5. Answer in the owner's preferred style if recorded; otherwise short and plain."""},
 {"name":"capture-memory","title":"Capture new memory safely","trigger":"The owner shares a durable fact, preference, decision or project update worth keeping.",
  "tools":["search","memory_prepare_ingest","memory_submit_extraction","memory_verify_ingest","memory_commit_ingest"],"scopes":["memory:read","memory:write"],
  "body":"""1. Search first for duplicates/contradictions; update the existing entity ID instead of creating a near-duplicate.
2. Ask before writing unless the owner has approved the plan in this chat.
3. memory_prepare_ingest with the exact source text, correct domain (personal vs work), approval_state=proposed unless the owner approved it.
4. Extract entities in upstream Substrate categories with full source-unit coverage; every unit extracted or explicitly excluded with reason.
5. Submit, verify separately (unsupported additions, omissions, wrong domain, secrets), then commit.
6. Never store passwords, API keys, OTPs, card/government IDs or salary history. Inferred preferences stay Proposed until the owner confirms.
7. Report created/updated entity IDs."""},
 {"name":"communication-style","title":"Communicate the owner's way","trigger":"Drafting, replying, presenting or explaining anything for the owner.",
  "tools":["search","fetch"],"scopes":["memory:read","domain:personal"],
  "body":"""1. Search memory for the owner's communication and design preferences and follow them.
2. If none are recorded, use simple natural direct language; match the owner's language when they switch.
3. One small question at a time with selectable options when choices are clear.
4. Honest and direct; no flattery, jargon or walls of text.
5. Ask again before publishing/posting publicly unless the owner has explicitly approved it."""},
 {"name":"decision-check","title":"Decision check","trigger":"The owner faces a choice, trade-off or important decision.",
  "tools":["memory_context_pack","search","memory_traverse"],"scopes":["memory:read"],
  "body":"""1. Recall relevant values, principles, past decisions and constraints with citations.
2. State the real goal, options, decisive evidence, trade-offs, failure modes and material uncertainties.
3. Check counterevidence against your preferred option.
4. Give one clear recommendation with the one reason that matters; the owner decides.
5. If they decide, offer capture-memory to record it as a confirmed decision."""},
 {"name":"project-status","title":"Project status briefing","trigger":"Status, progress or next step for any project recorded in memory.",
  "tools":["search","memory_traverse","memory_status"],"scopes":["memory:read"],
  "body":"""1. Search the project entity, traverse relationships depth 1-2. Work-domain details need the work scope; never leak them into personal contexts.
2. Report: current state, evidence, open questions/risks, next step — each cited by entity ID.
3. Separate verified status from plans; a plan is not implementation, partial is not complete.
4. Respect recorded statuses: old ideas stay old ideas, inactive items stay inactive."""},
 {"name":"meeting-support","title":"Passive meeting support","trigger":"Preparing for or debriefing a meeting, or drafting what the owner could say.",
  "tools":["memory_context_pack","search"],"scopes":["memory:read"],
  "body":"""1. Recall project context and the owner's communication preferences.
2. Explain what is likely being asked, what is unclear, and offer a clear short response the owner can choose to say.
3. Stay passive and under the owner's control: never speak for them, reply automatically, or act outside the meeting.
4. Keep verbatim quotes distinct from interpretation; flag ambiguity as uncertain.
5. Recording/transcription only with necessary permissions and consent."""},
 {"name":"framework-selector","title":"Framework selector","trigger":"Big research, big building/coding, or an important decision.",
  "tools":["search","fetch"],"scopes":["memory:read","domain:personal"],
  "body":"""1. Search memory for the owner's frameworks, principles and working agreements; apply only what is recorded and approved.
2. Scale rigour to stakes and complexity; never switch modes or frameworks silently if the owner requires approval.
3. Distinguish facts, inferences, hypotheses and unknowns; check counterevidence.
4. Show distilled results, not procedure or chain-of-thought."""},
 {"name":"contradiction-check","title":"Contradiction and staleness check","trigger":"New information conflicts with memory, or memory may be outdated.",
  "tools":["search","fetch","memory_traverse","memory_compare"],"scopes":["memory:read"],
  "body":"""1. Search for the conflicting entities, then call memory_compare on their IDs to see content, provenance, status, dates and difference signals side by side before answering.
2. Present both versions with IDs and dates, name which has stronger signals (Confirmed/newer) and why; the owner's current explicit instruction wins over stored memory.
3. Do not silently overwrite. Ask the owner one small question with options when the truth is theirs to confirm.
4. After they confirm, update the same entity ID (ID-preserving) via capture-memory; archive superseded material, never delete IDs."""},
]
def list_skills(): return [{k:s[k] for k in ("name","title","trigger","tools","scopes")} for s in SKILLS]
def get_skill(name):
    for s in SKILLS:
        if s["name"]==name:
            return {**s,"uri":f"skill://{name}","markdown":f"# {s['title']}\n\nTrigger: {s['trigger']}\nTools: {', '.join(s['tools'])}\nScopes: {', '.join(s['scopes'])}\n\n{s['body']}\n"}
    raise KeyError(f"Unknown skill: {name}. Available: {', '.join(s['name'] for s in SKILLS)}")
