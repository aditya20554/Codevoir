from __future__ import annotations

import re
from typing import Any

from app.learning_agent.services.source_store import get_chunks_for_docs, save_generated_output
from app.learning_agent.services.vector_store import search_chunks, source_summaries
from app.services.llm_service import llm_service

GENERATION_PROMPTS = {
    "summary": "Create a deep, source-grounded study summary for interview preparation. Use this exact markdown structure with exactly these ## headings: ## Core Idea, ## Key Takeaways, ## How It Works, ## Real Example, ## Common Mistakes, ## Interview Answer, ## Quick Revision. Rules: (1) Every section must contain substantive content pulled directly from the source — no filler, no generic advice. (2) ## Key Takeaways must have 6-8 bullet points with specific technical details, numbers, names, or commands from the source. (3) ## How It Works must explain the actual mechanism step by step in 5-7 bullets. (4) ## Real Example must describe a concrete scenario or use case from the source in plain text — do NOT put code as a heading; if showing code, embed it inside this section as an inline code block. (5) ## Common Mistakes must list 3-5 specific, source-backed pitfalls. (6) ## Interview Answer must be a 3-4 sentence confident answer a candidate would actually say. (7) ## Quick Revision must be 4-6 one-liner bullets for rapid review.",
    "notes": "Create polished source-grounded summary notes for interview preparation. Use this exact markdown structure with exactly these ## headings: ## Core Idea, ## Key Takeaways, ## How It Works, ## Real Example, ## Common Mistakes, ## Interview Answer, ## Quick Revision. Rules: (1) Extract the most important ideas from the selected source — no vague filler. (2) ## Key Takeaways must have 5-7 specific technical bullets from the source. (3) ## Real Example must be a concrete use case in plain text — if including code, embed it inline inside this section, never as a standalone heading. (4) ## Common Mistakes must list 3-4 source-specific pitfalls. (5) ## Interview Answer must be 2-3 confident sentences. (6) Keep it accurate, structured, and revision-friendly.",
    "cheatsheet": "Create a compact visual cheatsheet. Prefer markdown tables with columns: Concept, Meaning, Example, Interview Tip. Keep rows concise.",
    "flashcards": "Create 5-8 polished active recall flashcards from the strongest key highlights in the source context or supplied summary. Use this exact repeated format only: Q: question text on one line, A: answer text on the next line. Every question must test a concrete highlight, definition, tradeoff, example, edge case, or interview-worthy insight that appears in the source. Every answer must be source-grounded, concise, complete, and useful for revision. Avoid generic questions like 'What is key point 1?' or answers that merely restate the question.",
    "interview_questions": "Generate beginner, intermediate, advanced, and project-based interview questions. Use headings and for each question include: Ideal Answer, Follow-up, and What the interviewer tests.",
    "revision_plan": "Create a practical 3-day visual revision plan with Day 1, Day 2, Day 3 headings, tasks, flashcard practice, mock interview tasks, and success checkpoints.",
    "project_pitch": "If repository/project content exists, create a 60-second project pitch, 2-minute technical explanation, architecture walkthrough, challenges, and likely interviewer questions. Use clean headings and bullets.",
    "flowchart": "Create a deep expandable learning flowchart from the selected documentation. Output only a section titled ## Flowchart. Use 8-12 top-level numbered nodes that cover the document broadly, not just an overview. Under every top-level node, include 4-7 indented '-' subnodes. Under important subnodes, add 2-4 deeper indented '-' bullets that teach the exact details: commands, code/config examples, parameters, prerequisites, workflow sequence, failure modes, caveats, comparisons, and interview angles. If the source contains CLI commands, code snippets, config, filenames, APIs, flags, ports, paths, or examples, preserve them as inline-code child nodes. Avoid generic labels like 'key components' unless followed by specific named concepts from the source. Do not include Mermaid, code fences, diagrams-as-code, or multiple columns. The result should feel like a click-to-expand study map that can guide a learner through the whole documentation in depth.",
    "mindmap": "Create a deep expandable learning flowchart from the selected documentation. Output only a section titled ## Flowchart. Use 8-12 top-level numbered nodes that cover the document broadly, not just an overview. Under every top-level node, include 4-7 indented '-' subnodes. Under important subnodes, add 2-4 deeper indented '-' bullets that teach the exact details: commands, code/config examples, parameters, prerequisites, workflow sequence, failure modes, caveats, comparisons, and interview angles. If the source contains CLI commands, code snippets, config, filenames, APIs, flags, ports, paths, or examples, preserve them as inline-code child nodes. Avoid generic labels like 'key components' unless followed by specific named concepts from the source. Do not include Mermaid, code fences, diagrams-as-code, or multiple columns. The result should feel like a click-to-expand study map that can guide a learner through the whole documentation in depth.",
    "weak_answer_rewrite": "Rewrite the weak answer into a strong interview answer. Include: score out of 100, what is weak, improved answer, why it is stronger, and a 3-line practice tip.",
    "source_mock_interview": "Create a source-grounded mock interview from the selected material. Generate exactly 6 questions unless asked otherwise. For each question include: Question, Expected Points, Follow-up, and What It Tests. Use clear markdown headings.",
    "skill_gap_heatmap": "Create a visual skill-gap heatmap for a student. Use exactly this markdown structure: ## Skill Gap Heatmap, then lines like React: 78/100 - reason, DSA: 62/100 - reason, Communication: 70/100 - reason, System Design: 55/100 - reason, Projects: 82/100 - reason. Then add ## Priority Fixes and ## Next 48 Hours.",
    "first_impression_simulator": "Simulate what a judge, interviewer, or evaluator understands in the first 10 seconds from the selected sources/project. Include: first impression, wow factor, red flags, strongest proof, missing proof, improved project positioning, and a crisp evaluator-friendly summary.",
    "opportunity_kit": "Create a complete opportunity application kit. Include: application pitch, project positioning, resume keywords, likely screening questions, 3-day prep plan, and a short submission checklist. Keep it ethical and user-controlled.",
    "judge_demo_kit": "Create a hackathon judge demo kit for this product/project. Include: 20-second opening, problem statement, live demo script, wow moments, architecture explanation, monetization angle, impact metrics, and closing line.",
    "architecture_map": "Create a project architecture map from the selected source/repository. Use this exact markdown structure: ## Architecture Map, ## Layers, then lines like Frontend: role -> connects to API Layer, Backend API: role -> connects to Services, AI/RAG Service: role -> connects to Vector Store, Database: role -> connects to Persistence. Add ## Critical Flows with 3 numbered flows and ## Scalability Notes.",
    "interview_replay_timeline": "Create a live interview replay timeline from the available interview/source context. Use this exact markdown structure: ## Interview Replay Timeline, then timestamp lines like 00:00 - Strong - Opening clarity, 01:20 - Weak - Missing production tradeoff, 02:40 - Improved - Better example. Add ## Turning Points and ## Next Practice Loop.",
    "evidence_coverage_meter": "Create a colorful evidence coverage report for the selected source answer. Use exactly these score lines: Evidence Coverage: 84/100 - reason, Source Relevance: 91/100 - reason, Completeness: 72/100 - reason, Freshness: 76/100 - reason, Confidence: 88/100 - reason. Then add ## Missing Context and ## Trust Notes.",
    "knowledge_graph": "Create a knowledge graph from the source material. Use this exact markdown structure: ## Knowledge Graph, then relationship lines like React -> Reconciliation: compares UI trees, Keys -> Reconciliation: stabilizes list identity, useMemo -> Performance: avoids recalculation. Add ## Most Important Links and ## Interview Angles.",
    "answer_studio": "Create an answer studio output for improving an interview response. Include: ## Before, ## After, ## Score Improvement with lines Clarity: 72/100 - reason, Technical Depth: 80/100 - reason, Production Reasoning: 68/100 - reason, Confidence: 84/100 - reason, and ## Practice Loop. If no answer is provided, create a template using source context.",
}


def generate_material(
    *,
    generation_type: str,
    doc_ids: list[str],
    user_id: str,
    weak_topics: list[str] | None = None,
    extra_context: str = "",
) -> dict[str, Any]:
    weak_topics = weak_topics or []
    query = " ".join(weak_topics) or extra_context or generation_type.replace("_", " ")
    results = search_chunks(query, doc_ids=doc_ids, user_id=user_id, top_k=16)
    if generation_type in {"flowchart", "mindmap"}:
        results = _flowchart_coverage_chunks(doc_ids, user_id) or results
    elif generation_type in {"summary", "notes", "project_pitch", "architecture_map", "judge_demo_kit"}:
        results = _overview_first_chunks(doc_ids, user_id) or results
    elif generation_type == "flashcards":
        results = get_chunks_for_docs(doc_ids, user_id) or results
    sources = source_summaries(results)
    context = _context_from_results(results, max_chars_per_chunk=1000 if generation_type in {"flowchart", "mindmap"} else 0)
    if not context and not extra_context and not weak_topics:
        output = "Upload or select a source first, then I can generate this material from your documents."
        return {"output": output, "sources": []}
    if generation_type == "flashcards":
        output = _source_locked_flashcards(results, weak_topics, extra_context)
        save_generated_output(user_id, generation_type, output, doc_ids, sources)
        return {"output": output, "sources": sources}

    instruction = GENERATION_PROMPTS.get(generation_type, GENERATION_PROMPTS["notes"])
    system_prompt = "You are CodeVoir's AI Learning Agent. Generate practical, source-grounded interview preparation material."
    user_payload = f"""
Task:
{instruction}

Weak topics, if any:
{', '.join(weak_topics) if weak_topics else 'None provided'}

Extra context:
{extra_context or 'None'}

Source context:
{context or 'No indexed context available; use only the supplied weak topics and extra context.'}

Rules:
- Be concrete and useful for students preparing for interviews.
- Do not claim a source says something unless it appears in source context.
- Use markdown formatting.
- For flowcharts, do not stop at category names. Every branch must drill into concrete source details and include commands/code/config/examples when present.
""".strip()
    fallback = _fallback_generation(generation_type, weak_topics, results, extra_context)
    if generation_type in {"flowchart", "mindmap"}:
        max_tokens = 3600
    elif generation_type in {"summary", "notes"}:
        max_tokens = 2800
    else:
        max_tokens = 1800
    output = llm_service.generate(system_prompt, user_payload, fallback=fallback, temperature=0.42, max_tokens=max_tokens)
    save_generated_output(user_id, generation_type, output, doc_ids, sources)
    return {"output": output, "sources": sources}


def generate_session_plan(*, session: dict[str, Any] | None, doc_ids: list[str], user_id: str) -> dict[str, Any]:
    weak_topics = _extract_weak_topics(session or {})
    extra = ""
    if session:
        extra = f"Round: {session.get('round_type')}\nCompany: {session.get('target_company')}\nRole: {session.get('job_role')}\nSummary: {session.get('summary') or session.get('report', {}).get('summary', '')}"
    return generate_material(
        generation_type="revision_plan",
        doc_ids=doc_ids,
        user_id=user_id,
        weak_topics=weak_topics,
        extra_context=extra,
    )


def generate_opportunity_prep(*, title: str, description: str, url: str, resume_profile: dict[str, Any], user_id: str) -> str:
    system_prompt = "You are CodeVoir's Opportunity Preparation Agent. Help a student prepare for a hackathon, job, internship, or competition."
    payload = {
        "opportunity_title": title,
        "description": description,
        "url": url,
        "resume_profile": resume_profile,
        "required_output": [
            "why the user matches",
            "missing skills",
            "application pitch",
            "project idea or preparation strategy",
            "likely interview/judging questions",
            "3-day preparation plan",
        ],
    }
    fallback = f"## Preparation plan for {title}\n\n- Review the opportunity requirements.\n- Match your resume skills to the listed skills.\n- Prepare a short pitch explaining why your projects fit.\n- Practice 5 technical and 3 HR questions.\n- Use CodeVoir's Learning Agent to revise any missing skills."
    return llm_service.generate(system_prompt, payload, fallback=fallback, temperature=0.45, max_tokens=950)


def generate_weak_answer_rewrite(*, question: str, answer: str, target_role: str, doc_ids: list[str], user_id: str) -> dict[str, Any]:
    query = question or answer[:240] or "weak interview answer"
    results = search_chunks(query, doc_ids=doc_ids, user_id=user_id, top_k=5)
    sources = source_summaries(results)
    context = _context_from_results(results)
    system_prompt = "You are CodeVoir's strict but helpful interview coach."
    user_payload = f"""
Rewrite and improve this weak interview answer.

Target role: {target_role or 'Not specified'}
Question: {question or 'Not provided'}
Candidate answer:
{answer}

Relevant source context:
{context or 'No source context available.'}

Return in this exact structure:
## Score
Give a score out of 100 and one-line reason.

## What is weak
Bullet points.

## Strong answer
Rewrite the answer like a confident candidate.

## Why this works
Explain why the improved version is better.

## Practice tip
Give 3 short tips.
""".strip()
    fallback = (
        "## Score\n60/100 — the answer needs clearer structure, technical depth, and evidence.\n\n"
        "## What is weak\n- It is too generic.\n- It does not explain tradeoffs or impact.\n- It lacks examples.\n\n"
        f"## Strong answer\n{answer}\n\nI would strengthen this by adding context, a technical reason, measurable impact, and one practical example.\n\n"
        "## Why this works\nIt gives the interviewer proof that you understand the decision, not just the tool name.\n\n"
        "## Practice tip\n1. Use Situation → Action → Result.\n2. Add one technical tradeoff.\n3. End with measurable impact."
    )
    output = llm_service.generate(system_prompt, user_payload, fallback=fallback, temperature=0.38, max_tokens=950)
    save_generated_output(user_id, "weak_answer_rewrite", output, doc_ids, sources)
    return {"output": output, "sources": sources}


def generate_source_mock_interview(*, doc_ids: list[str], user_id: str, difficulty: str = "medium", count: int = 6) -> dict[str, Any]:
    query = f"{difficulty} technical interview questions architecture concepts implementation tradeoffs"
    results = search_chunks(query, doc_ids=doc_ids, user_id=user_id, top_k=10)
    sources = source_summaries(results)
    context = _context_from_results(results)
    if not context:
        return {"output": "Upload or select a source first, then I can create a source-based mock interview.", "sources": []}
    system_prompt = "You are CodeVoir's source-grounded technical interviewer."
    user_payload = f"""
Create a mock interview from the selected source material.

Difficulty: {difficulty}
Number of questions: {count}

Source context:
{context}

Return in this exact format:
## Mock Interview From Source

### Q1: <question>
Expected Points:
- ...
Follow-up:
- ...
What It Tests:
- ...

Repeat until Q{count}. Keep questions grounded in the source.
""".strip()
    fallback = "## Mock Interview From Source\n\n" + "\n".join(
        f"### Q{idx}: Explain one important concept from the selected source.\nExpected Points:\n- Define the concept.\n- Explain why it matters.\n- Give one practical example.\nFollow-up:\n- How would you use this in a project?\nWhat It Tests:\n- Concept clarity and interview communication.\n"
        for idx in range(1, count + 1)
    )
    output = llm_service.generate(system_prompt, user_payload, fallback=fallback, temperature=0.44, max_tokens=1300)
    save_generated_output(user_id, "source_mock_interview", output, doc_ids, sources)
    return {"output": output, "sources": sources}


def generate_flowchart_branch(
    *,
    node_text: str,
    parent_context: str,
    doc_ids: list[str],
    user_id: str,
    depth: int = 1,
) -> dict[str, Any]:
    query = " ".join(part for part in [parent_context, node_text, "commands code config examples caveats workflow"] if part).strip()
    results = search_chunks(query, doc_ids=doc_ids, user_id=user_id, top_k=14)
    if not results:
        results = _flowchart_coverage_chunks(doc_ids, user_id)[:14]
    sources = source_summaries(results)
    context = _context_from_results(results, max_chars_per_chunk=1200)
    code_points = _flowchart_code_points(results, "")
    code_context = "\n".join(f"- `{snippet}`" for snippet in code_points[:10])

    fallback = _fallback_flowchart_branch(node_text=node_text, results=results, code_points=code_points)
    if not context:
        return {"children": _parse_flowchart_children(fallback), "sources": sources}

    system_prompt = "You are CodeVoir's documentation mapping agent. Expand one clicked flowchart node into deeper source-grounded learning branches."
    user_payload = f"""
Clicked node:
{node_text}

Parent path/context:
{parent_context or 'Not provided'}

Current depth:
{depth}

Relevant source context:
{context}

Commands/config/code found near this branch:
{code_context or 'None detected in the retrieved source context.'}

Return only markdown bullets. Requirements:
- Create 5-10 child bullets for this exact node.
- Under each child, add 2-5 deeper bullets with concrete facts, commands, code/config, parameters, examples, caveats, or failure modes from the source.
- Preserve source terminology and inline-code snippets with backticks.
- Do not return generic labels unless they are followed by exact detail.
- Do not include headings, summaries, Mermaid, or code fences.
""".strip()
    output = llm_service.generate(system_prompt, user_payload, fallback=fallback, temperature=0.35, max_tokens=1900)
    children = _parse_flowchart_children(output) or _parse_flowchart_children(fallback)
    return {"children": children[:12], "sources": sources}


def _context_from_results(results: list[dict[str, Any]], *, max_chars_per_chunk: int = 0) -> str:
    chunks = []
    for index, item in enumerate(results, start=1):
        meta = item.get("metadata") or {}
        label = meta.get("file_path") or meta.get("url") or meta.get("source") or meta.get("title") or "source"
        text = str(item.get("text", "") or "")
        if max_chars_per_chunk and len(text) > max_chars_per_chunk:
            text = _clip_source_context(text, max_chars_per_chunk)
        chunks.append(f"[Source {index}: {label}]\n{text}")
    return "\n\n---\n\n".join(chunks)


def _clip_source_context(text: str, limit: int) -> str:
    text = _remove_source_noise(text)
    if len(text) <= limit:
        return text
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    code_lines = [
        line for line in lines
        if re.search(r"^(?:\$|>|PS>|docker\s|npm\s|pnpm\s|yarn\s|pip\s|python\s|git\s|curl\s|kubectl\s|FROM|RUN|CMD|COPY|services:|image:|ports:|volumes:)", line, re.I)
    ][:8]
    prose = text[:limit].rsplit(" ", 1)[0]
    if code_lines:
        return prose + "\n\nSource commands/config examples:\n" + "\n".join(code_lines)
    return prose


def _overview_first_chunks(doc_ids: list[str], user_id: str) -> list[dict[str, Any]]:
    chunks = get_chunks_for_docs(doc_ids, user_id)
    if not chunks:
        return []

    def rank(item: dict[str, Any]) -> tuple[int, int]:
        meta = item.get("metadata") or {}
        file_path = str(meta.get("file_path") or meta.get("source") or "").lower()
        if meta.get("source_role") == "repo_overview" or "repository_overview" in file_path:
            return (0, int(meta.get("chunk_index") or 0))
        if "readme" in file_path:
            return (1, int(meta.get("chunk_index") or 0))
        if file_path.endswith(("package.json", "pyproject.toml", "requirements.txt")):
            return (2, int(meta.get("chunk_index") or 0))
        return (3, int(meta.get("chunk_index") or 0))

    return sorted(chunks, key=rank)[:20]


def _flowchart_coverage_chunks(doc_ids: list[str], user_id: str) -> list[dict[str, Any]]:
    chunks = get_chunks_for_docs(doc_ids, user_id)
    if not chunks:
        return []

    def chunk_order(item: dict[str, Any]) -> tuple[str, int, int]:
        meta = item.get("metadata") or {}
        doc_id = str(meta.get("doc_id") or item.get("doc_id") or "")
        item_index = int(meta.get("item_index") or 0)
        chunk_index = int(meta.get("chunk_index") or 0)
        return (doc_id, item_index, chunk_index)

    ordered = sorted(chunks, key=chunk_order)
    if len(ordered) <= 40:
        return ordered

    selected: list[dict[str, Any]] = []
    selected.extend(ordered[:6])
    remaining_slots = 34
    span = max(len(ordered) - 4, 1)
    used_ids = {item.get("id") for item in selected}
    for slot in range(remaining_slots):
        index = 4 + round((span - 1) * (slot / max(remaining_slots - 1, 1)))
        item = ordered[min(index, len(ordered) - 1)]
        if item.get("id") not in used_ids:
            selected.append(item)
            used_ids.add(item.get("id"))
    return selected[:40]


def _fallback_generation(generation_type: str, weak_topics: list[str], results: list[dict[str, Any]], extra_context: str) -> str:
    excerpt = (results[0].get("text") if results else extra_context) if (results or extra_context) else ""
    clean_points = _fallback_points(excerpt)
    if generation_type == "flashcards":
        return _source_locked_flashcards(results, weak_topics, extra_context)
    if generation_type in {"flowchart", "mindmap"}:
        return _fallback_flowchart(results, extra_context)
    title = "Summary Notes" if generation_type in {"notes", "summary"} else generation_type.replace("_", " ").title()
    return (
        f"## {title}\n\n"
        + ("\n".join(f"- {point}" for point in clean_points) if clean_points else "- No clean source context was available from this URL.")
    )


def _fallback_flowchart(results: list[dict[str, Any]], extra_context: str) -> str:
    points = _flowchart_points(results, extra_context)
    code_points = _flowchart_code_points(results, extra_context)
    if not points:
        return "## Flowchart\n\n1. Source material\n   - Upload or select a source with readable documentation text.\n   - Regenerate the flowchart after indexing the documentation."

    bucket_size = max(3, min(5, (len(points) + 3) // 4))
    buckets = [
        ("Foundations and vocabulary", points[0:bucket_size]),
        ("Core components and relationships", points[bucket_size:bucket_size * 2]),
        ("Workflows and usage paths", points[bucket_size * 2:bucket_size * 3]),
        ("Constraints, caveats, and advanced details", points[bucket_size * 3:bucket_size * 4]),
    ]
    lines = ["## Flowchart"]
    step = 1
    for title, bucket in buckets:
        if not bucket:
            continue
        lines.append(f"{step}. {title}")
        for point in bucket:
            subject = _flashcard_subject(point) or _flashcard_focus(point, step)
            terms = [term for term in _domain_terms(point) if term.lower() != subject.lower()][:3]
            lines.append(f"   - {subject}")
            lines.append(f"     - {_concept_flashcard_answer(point)}")
            if terms:
                lines.append(f"     - Related terms: {', '.join(terms)}")
        if step == 3 and code_points:
            lines.append("   - Commands, code, or configuration from the source")
            for snippet in code_points[:8]:
                lines.append(f"     - `{snippet}`")
        step += 1
    return "\n".join(lines)


def _fallback_flowchart_branch(node_text: str, results: list[dict[str, Any]], code_points: list[str]) -> str:
    points = _flowchart_points(results, "")
    relevant = _rank_branch_points(node_text, points)[:10]
    if not relevant and code_points:
        relevant = [f"Command or config: {snippet}" for snippet in code_points[:6]]
    if not relevant:
        relevant = [f"Review the source context for {node_text} and connect definition, usage, caveats, and examples."]

    lines: list[str] = []
    for point in relevant[:8]:
        subject = _flashcard_subject(point) or _flashcard_focus(point, 1)
        lines.append(f"- {subject}")
        lines.append(f"  - {_concept_flashcard_answer(point)}")
        terms = [term for term in _domain_terms(point) if term.lower() != subject.lower()][:3]
        if terms:
            lines.append(f"  - Related source terms: {', '.join(terms)}")

    if code_points:
        lines.append("- Commands, code, and configuration")
        for snippet in code_points[:8]:
            lines.append(f"  - `{snippet}`")
    return "\n".join(lines)


def _rank_branch_points(node_text: str, points: list[str]) -> list[str]:
    query_terms = set(re.findall(r"[a-z0-9][a-z0-9+#._-]*", node_text.lower()))

    def rank(point: str) -> tuple[int, float]:
        point_terms = set(re.findall(r"[a-z0-9][a-z0-9+#._-]*", point.lower()))
        overlap = len(query_terms & point_terms)
        return (-overlap, -_concept_score(point))

    return sorted(points, key=rank)


def _parse_flowchart_children(markdown: str) -> list[dict[str, Any]]:
    items: list[tuple[int, str]] = []
    for line in (markdown or "").splitlines():
        match = re.match(r"^(\s*)(?:[-*•]|\d+[.)])\s+(.*)$", line)
        if not match:
            continue
        text = _normalize_generated_node_text(match.group(2))
        if text:
            items.append((len(match.group(1).replace("\t", "  ")) // 2, text))
    if not items:
        return []

    roots: list[dict[str, Any]] = []
    stack: list[dict[str, Any] | None] = []
    base_depth = min(depth for depth, _ in items)
    for depth, text in items:
        normalized_depth = max(0, depth - base_depth)
        node = {"text": text, "children": []}
        if normalized_depth <= 0 or not roots:
            roots.append(node)
            stack = [node]
            continue
        parent_depth = min(normalized_depth - 1, len(stack) - 1)
        parent = stack[parent_depth] if parent_depth >= 0 else roots[-1]
        if not parent:
            parent = roots[-1]
        parent.setdefault("children", []).append(node)
        if len(stack) <= normalized_depth:
            stack.extend([None] * (normalized_depth - len(stack) + 1))
        stack[normalized_depth] = node
        del stack[normalized_depth + 1 :]
    return roots


def _normalize_generated_node_text(text: str) -> str:
    text = re.sub(r"[*_]+", "", text or "").strip()
    text = re.sub(r"\s+", " ", text)
    return text[:500]


def _flowchart_points(results: list[dict[str, Any]], extra_context: str) -> list[str]:
    points = _source_highlights(results, extra_context)
    seen = {re.sub(r"\W+", " ", point).strip().lower()[:120] for point in points}
    texts = [str(item.get("text", "")) for item in results if item.get("text")]
    if extra_context:
        texts.append(extra_context)

    for text in texts:
        clean = _remove_source_noise(text)
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", clean):
            sentence = re.sub(r"\s+", " ", sentence).strip(" -\t")
            if len(sentence) < 28 or len(sentence) > 360:
                continue
            if re.search(r"\b(skip to content|navigation menu|sign in|pricing|contact sales|copyright|privacy|subscribe)\b", sentence, re.I):
                continue
            if _concept_score(sentence) < 1.2 and not _domain_terms(sentence):
                continue
            key = re.sub(r"\W+", " ", sentence).strip().lower()[:120]
            if key in seen:
                continue
            seen.add(key)
            points.append(sentence[:260])
            if len(points) >= 24:
                return points
    return points[:24]


def _flowchart_code_points(results: list[dict[str, Any]], extra_context: str) -> list[str]:
    texts = [str(item.get("text", "")) for item in results if item.get("text")]
    if extra_context:
        texts.append(extra_context)
    snippets: list[str] = []
    seen: set[str] = set()
    code_patterns = (
        r"(?m)^\s*(?:\$|>|PS>|C:\\|docker\s|npm\s|pnpm\s|yarn\s|pip\s|python\s|uvicorn\s|git\s|curl\s|kubectl\s|helm\s|sudo\s|apt\s|brew\s)[^\n]{3,180}$",
        r"(?m)^\s*(?:FROM|RUN|CMD|ENTRYPOINT|COPY|ADD|WORKDIR|EXPOSE|ENV|ARG|services:|image:|ports:|volumes:|environment:)[^\n]{0,180}$",
        r"\b(?:docker|npm|pnpm|yarn|pip|python|uvicorn|git|curl|kubectl|helm)\s+[^.;\n]{3,160}",
        r"\b(?:FROM|RUN|CMD|ENTRYPOINT|COPY|ADD|WORKDIR|EXPOSE|ENV|ARG)\s+[^.;\n]{1,140}",
        r"`([^`\n]{3,160})`",
    )
    for text in texts:
        clean = _remove_source_noise(text)
        for pattern in code_patterns:
            for match in re.finditer(pattern, clean):
                snippet = match.group(1) if match.groups() else match.group(0)
                snippet = re.sub(r"\s+", " ", snippet).strip(" `")
                if len(snippet) < 3 or re.search(r"^(click|menu|page|sign in|pricing)\b", snippet, re.I):
                    continue
                key = snippet.lower()[:160]
                if key in seen:
                    continue
                seen.add(key)
                snippets.append(snippet)
                if len(snippets) >= 12:
                    return snippets
    return snippets


def _source_locked_flashcards(results: list[dict[str, Any]], weak_topics: list[str], extra_context: str) -> str:
    points = _source_highlights(results, extra_context)
    fallback = _fallback_flashcards(points, weak_topics)
    if not points or points[0].startswith("No clean source context"):
        return fallback

    concept_context = "\n".join(f"- {point}" for point in points[:12])
    system_prompt = (
        "You are CodeVoir's Learning Agent. Create conceptual active-recall flashcards from documentation. "
        "Focus on understanding, not copied website text."
    )
    user_payload = f"""
Create 6-8 conceptual flashcards from these source-grounded highlights.

Source highlights:
{concept_context}

Rules:
- Output only repeated Q/A pairs.
- Use exactly this format:
Q: <question>
A: <answer>
- Questions must test concepts, purpose, workflow, tradeoffs, or interview-relevant reasoning.
- Answers must explain the idea in 1-2 clear sentences using source terms.
- Do not use navigation text, page chrome, copyright text, sidebar labels, or random copied fragments.
- Do not ask vague questions like "What is key point 1?"
""".strip()
    output = llm_service.generate(system_prompt, user_payload, fallback=fallback, temperature=0.28, max_tokens=900)
    return _valid_flashcards(output) or fallback


def _source_highlights(results: list[dict[str, Any]], extra_context: str) -> list[str]:
    candidates: list[tuple[float, int, str]] = []
    source_texts = [str(item.get("text", "")) for item in results if item.get("text")]
    if extra_context:
        source_texts.append(extra_context)

    for source_index, text in enumerate(source_texts[:80]):
        for point in _fallback_points(text, limit=14):
            score = _concept_score(point)
            if score <= 0:
                continue
            candidates.append((score, source_index, point))

    candidates.sort(key=lambda item: (-item[0], item[1]))
    highlights: list[str] = []
    seen: set[str] = set()
    for _, _, point in candidates:
        key = re.sub(r"\W+", " ", point).strip().lower()[:140]
        if not key or key in seen:
            continue
        seen.add(key)
        highlights.append(point)
        if len(highlights) >= 12:
            break
    return _order_learning_points(highlights)


def _order_learning_points(points: list[str]) -> list[str]:
    def rank(point: str) -> tuple[int, str]:
        lower = point.lower()
        if re.search(r"\b(is|are|means|refers to|define|defines)\b", lower):
            return (0, lower)
        if re.search(r"\b(component|service|module|client|server|api|model|schema|file|config|configuration)\b", lower):
            return (1, lower)
        if re.search(r"\b(create|build|run|deploy|configure|install|query|index|validate|authenticate|cache|scale|workflow|pipeline)\b", lower):
            return (2, lower)
        return (3, lower)

    return sorted(points, key=rank)


def _fallback_flashcards(points: list[str], weak_topics: list[str]) -> str:
    topics = [topic.strip() for topic in weak_topics if topic.strip()]
    seed_points = points[:8]
    if len(seed_points) < 5:
        seed_points.extend(
            f"Review {topic} by connecting the definition, why it matters, and one interview example."
            for topic in topics
        )
    if not seed_points:
        seed_points = [
            "No clean source context was available, so upload or select a source before generating flashcards.",
        ]

    cards: list[str] = []
    for index, point in enumerate(seed_points[:8], start=1):
        question = _concept_flashcard_question(point, index)
        answer = _concept_flashcard_answer(point)
        cards.append(f"Q: {question}\nA: {answer}.")
    return "\n\n".join(cards)


def _fallback_points(text: str, *, limit: int = 5) -> list[str]:
    text = _remove_source_noise(text)
    sentences = re.split(r"(?<=[.!?])\s+|\n+", re.sub(r"\s+", " ", text))
    points: list[str] = []
    for sentence in sentences:
        sentence = re.sub(r"\s+", " ", sentence).strip(" -\t")
        if not _is_teachable_sentence(sentence):
            continue
        points.append(sentence[:260])
        if len(points) == limit:
            break
    return points


def _remove_source_noise(text: str) -> str:
    text = re.sub(
        r"(Resetting focus:|You signed in with another tab or window\.|You signed out in another tab or window\.|"
        r"You switched accounts on another tab or window\.|Reload to refresh your session\.|Dismiss alert|"
        r"Skip to content|Navigation Menu|Toggle navigation|Sign in|Appearance settings|Search or jump to|"
        r"Was this page helpful\??|Edit this page|Request changes|Table of contents|On this page|"
        r"Copy page|Copy link|Previous page|Next page|Feedback|Copyright|All rights reserved|"
        r"Product offerings|Pricing|Contact sales|Get started|Download and install|"
        r"\{\{\s*message\s*\}\})",
        " ",
        text or "",
        flags=re.I,
    )
    return re.sub(r"\s+", " ", text).strip()


def _is_teachable_sentence(sentence: str) -> bool:
    if len(sentence) < 45 or len(sentence) > 420:
        return False
    if re.search(r"^(url|pdf|github|sign in|sign up|navigation|toggle|reload|dismiss|search|download|pricing|contact|products?)\b", sentence, re.I):
        return False
    if re.search(r"\b(cookie|privacy policy|terms of service|newsletter|subscribe|copyright|trademark)\b", sentence, re.I):
        return False
    words = re.findall(r"[A-Za-z][A-Za-z0-9+/#.-]*", sentence)
    if len(words) < 7:
        return False
    alpha_ratio = sum(ch.isalpha() for ch in sentence) / max(len(sentence), 1)
    if alpha_ratio < 0.55:
        return False
    lower = sentence.lower()
    concept_markers = (
        " is ", " are ", " means ", " refers to ", " allow ", " allows ", " lets ", " uses ", " provides ",
        " enables ", " helps ", " consists ", " contains ", " includes ", " requires ", " when ",
        " because ", " difference ", " compared ", " stores ", " runs ", " builds ", " creates ",
        " define ", " defines ", " persist ", " persists ", " communicate ", " communicates ", " share ",
        " packages ", " isolate ", " isolates ", " synchronize ", " synchronizes ", " preserve ", " preserves ",
        " remember ", " remembers ", " expose ", " exposes ",
    )
    return any(marker in lower for marker in concept_markers) or _concept_score(sentence) >= 2.2


def _concept_score(text: str) -> float:
    lower = text.lower()
    score = 0.0

    domain_terms = _domain_terms(text)
    score += min(len(domain_terms), 5) * 0.45

    if re.search(r"\b(is|are|means|refers to|allow|allows|enables|provides|uses|contains|includes)\b", lower):
        score += 1.4
    if re.search(r"\b(create|creates|define|defines|build|builds|run|runs|store|stores|persist|communicat|share|package|isolate|survive|connect|configure|deploy|manage|validate|render|index|query|authenticate|authorize|encrypt|cache|scale|monitor|debug|parse|compile|transform|synchroniz|preserve|remember|expose)\b", lower):
        score += 1.2
    if re.search(r"\b(why|because|tradeoff|instead|compared|difference|benefit|limitation)\b", lower):
        score += 1.0
    if re.search(r"\b(component|module|service|client|server|api|schema|model|database|queue|event|state|route|endpoint|request|response|token|session|permission|policy|workflow|pipeline|lifecycle|architecture|dependency|configuration|environment|runtime|interface)\b", lower):
        score += 0.9
    if re.search(r"\b(example|for example|such as|typically|common|recommended)\b", lower):
        score += 0.6
    if re.search(r"\b(click|menu|sidebar|page|documentation|learn more|search|download|pricing|contact sales|newsletter|subscribe|cookie|privacy)\b", lower):
        score -= 2.5
    return score


def _domain_terms(text: str) -> list[str]:
    terms: list[str] = []
    for phrase in re.findall(r"\b[A-Z][A-Za-z0-9+#.-]*(?:\s+[A-Z][A-Za-z0-9+#.-]*){0,3}\b", text):
        clean = phrase.strip()
        if len(clean) > 2 and clean.lower() not in {"the", "this", "these", "that", "note", "warning"}:
            terms.append(clean)
    for phrase in re.findall(r"\b[a-z][a-z0-9+#.-]*(?:[-_][a-z0-9+#.-]+)+\b|\b[a-z]+(?:\.[a-z0-9_-]+)+\b", text):
        terms.append(phrase)
    return list(dict.fromkeys(terms))


def _valid_flashcards(output: str) -> str:
    output = (output or "").strip()
    if len(re.findall(r"(?m)^Q:\s+", output)) < 4 or len(re.findall(r"(?m)^A:\s+", output)) < 4:
        return ""
    if re.search(r"\b(navigation menu|skip to content|sign in|pricing|contact sales|copyright|was this page helpful)\b", output, re.I):
        return ""
    return output


def _concept_flashcard_question(point: str, index: int) -> str:
    cleaned = re.sub(r"[*_`#]+", "", point).strip(" -\t")
    subject = _flashcard_subject(cleaned)
    lower = cleaned.lower()
    if subject:
        if any(term in lower for term in ("difference", "compared", "instead", "tradeoff")):
            return f"What tradeoff or comparison should you remember about {subject}?"
        if any(term in lower for term in ("allow", "allows", "enable", "enables", "help", "helps", "provide", "provides", "lets")):
            return f"What does {subject} help you do?"
        if any(term in lower for term in ("build", "run", "create", "define", "store", "mount", "configure", "deploy", "index", "query", "render", "validate", "authenticate", "cache", "scale", "synchroniz", "preserve", "remember", "expose", "connect")):
            return f"How does {subject} fit into the workflow?"
        return f"What is {subject}, and why does it matter?"
    return _direct_flashcard_question(point, index)


def _concept_flashcard_answer(point: str) -> str:
    answer = re.sub(r"\s+", " ", point).strip().rstrip(".")
    answer = re.sub(r"^(note|tip|important):\s*", "", answer, flags=re.I)
    if len(answer) > 240:
        answer = answer[:240].rsplit(" ", 1)[0]
    return answer


def _flashcard_subject(point: str) -> str:
    config_match = re.match(r"^([A-Za-z][A-Za-z0-9_.-]{1,40})\s*:", point)
    if config_match:
        return f"{config_match.group(1)} configuration"
    patterns = [
        r"^([A-Za-z][A-Za-z0-9 /+#._-]{2,70}?)\s+(?:is|are|means|refers to|allows?|lets|helps?|enables?|provides?|uses|contains|includes|creates?|defines?|builds?|runs?|stores?|manages?|configures?|synchronizes?|preserves?|remembers?|exposes?|connects?|isolates?)\b",
        r"\b(?:a|an|the)\s+([A-Za-z][A-Za-z0-9 /+#._-]{2,60}?)\s+(?:is|are|allows?|lets|helps?|enables?|provides?|creates?|defines?|stores?|manages?|synchronizes?|preserves?|remembers?|exposes?|connects?|isolates?)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, point, flags=re.I)
        if match:
            subject = re.sub(r"\s+", " ", match.group(1)).strip(" .,:;-")
            subject = re.sub(r"^(?:a|an|the)\s+", "", subject, flags=re.I)
            subject = _singular_flashcard_subject(subject)
            if 2 <= len(subject) <= 60:
                return subject

    terms = _domain_terms(point)
    if terms:
        return _singular_flashcard_subject(terms[0])

    nounish = re.findall(
        r"\b([a-z][a-z0-9+#._-]*(?:\s+[a-z][a-z0-9+#._-]*){0,2})\s+(?:is|are|allows?|enables|provides|creates?|stores?|manages?)\b",
        point,
        flags=re.I,
    )
    return _singular_flashcard_subject(nounish[0]) if nounish else ""


def _singular_flashcard_subject(subject: str) -> str:
    normalized = re.sub(r"\s+", " ", subject).strip()
    replacements = {
        "apis": "API",
        "containers": "container",
        "container images": "container image",
        "images": "image",
        "registries": "registry",
        "volumes": "volume",
        "networks": "network",
        "layers": "layer",
        "services": "service",
        "components": "component",
        "modules": "module",
        "schemas": "schema",
        "models": "model",
        "endpoints": "endpoint",
        "requests": "request",
        "responses": "response",
        "tokens": "token",
        "sessions": "session",
        "events": "event",
        "workflows": "workflow",
        "pipelines": "pipeline",
    }
    lower = normalized.lower()
    if lower in replacements:
        return replacements[lower]
    suffix_replacements = {
        " components": " component",
        " functions": " function",
        " classes": " class",
        " files": " file",
        " systems": " system",
        " applications": " application",
        " processes": " process",
        " instances": " instance",
        " subscriptions": " subscription",
        " lists": " list",
    }
    for suffix, replacement in suffix_replacements.items():
        if lower.endswith(suffix):
            return normalized[: -len(suffix)] + replacement
    if re.match(r"^[A-Za-z][A-Za-z0-9+#._-]*s$", normalized) and not lower.endswith(("ss", "us")):
        return normalized[:-1]
    return normalized


def _direct_flashcard_question(point: str, index: int) -> str:
    cleaned = re.sub(r"[*_`#]+", "", point).strip(" -\t")
    if not cleaned:
        return f"Explain highlight {index}?"
    if ":" in cleaned:
        subject, detail = cleaned.split(":", 1)
        subject = subject.strip()
        detail_words = re.findall(r"[A-Za-z0-9][A-Za-z0-9+/#-]*", detail)
        if subject and detail_words:
            return f"How does {subject} use {' '.join(detail_words[:6]).lower()}?"
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9+/#-]*", cleaned)
    if len(words) >= 6:
        subject = " ".join(words[:4])
        return f"How would you explain {subject}?"
    if len(words) >= 3:
        return f"Explain {' '.join(words[:5])}?"
    return f"Explain highlight {index}?"


def _flashcard_focus(point: str, index: int) -> str:
    cleaned = re.sub(r"[*_`#]+", "", point).strip()
    if ":" in cleaned:
        cleaned = cleaned.split(":", 1)[0]
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9+/#-]*", cleaned)
    if len(words) >= 3:
        return " ".join(words[:8]).lower()
    return f"highlight {index}"


def _extract_weak_topics(session: dict[str, Any]) -> list[str]:
    candidates: list[str] = []
    report = session.get("report") if isinstance(session.get("report"), dict) else {}
    for key in ("weak_areas", "improvement_areas", "gaps", "recommended_topics"):
        value = session.get(key) or report.get(key)
        if isinstance(value, list):
            candidates.extend(str(item) for item in value if item)
        elif isinstance(value, str):
            candidates.extend([part.strip() for part in value.split(",") if part.strip()])
    if not candidates:
        summary = session.get("summary") or report.get("summary") or ""
        # Safe generic fallback if reports do not expose structured weak areas.
        if "code" in summary.lower():
            candidates.append("code explanation and complexity analysis")
        if "communication" in summary.lower():
            candidates.append("structured interview communication")
    return candidates[:8] or ["project explanation", "core technical fundamentals", "interview communication"]
