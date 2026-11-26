"""Harvest the saved subagent runs into one row per run.

Reads `~/.claude/projects/<project>/<session>/subagents/agent-<id>.meta.json`,
the run's own `agent-<id>.jsonl`, and the parent session's `<session>.jsonl`.
Writes `runs.jsonl` (one row per meta file) and `summary.md` to the output folder,
`~/.cache/subagent-audit/` by default.

Standard library only. Prompt and result sizes are estimated at 4 characters per
token; the review cost is a rough proxy (see `review_output_tokens`), good for an
order of magnitude, not a token-exact count.
"""

import argparse
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

CHARS_PER_TOKEN = 4
AGENT_MESSAGE = '<agent-message from="{}"'
TASK_NOTIFICATION = "<task-id>{}</task-id>"
HARNESS_TOOLS = {"SubagentHandback"}  # the hand-back itself, not work done
STUB_RESULT = "report was delivered to you as a message from"


def read_jsonl(path: Path) -> list[dict]:
    """Read a jsonl file, skipping lines that do not parse.

    Args:
        path: The file to read.

    Returns:
        The parsed records, in file order; empty if the file is missing.
    """
    if not path.exists():
        return []
    records = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def text_of(content) -> str:
    """Flatten a message content (a string or a list of blocks) into text.

    Args:
        content: A message `content` value, a tool_result `content`, or None.

    Returns:
        The concatenated text of every text block.
    """
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    parts = []
    for block in content:
        if isinstance(block, dict) and isinstance(block.get("text"), str):
            parts.append(block["text"])
        elif isinstance(block, dict) and "content" in block:
            parts.append(text_of(block["content"]))
    return "\n".join(parts)


def blocks_of(record: dict) -> list[dict]:
    """Return the content blocks of a record's message, or an empty list.

    Args:
        record: One transcript record.

    Returns:
        The message's content blocks when content is a list.
    """
    content = (record.get("message") or {}).get("content")
    if not isinstance(content, list):
        return []
    return [block for block in content if isinstance(block, dict)]


def est_tokens(text: str) -> int:
    """Estimate a token count from a character count.

    Args:
        text: Any text.

    Returns:
        The rough token count.
    """
    return len(text) // CHARS_PER_TOKEN


def usage_by_message(records: list[dict]) -> dict[str, dict]:
    """Collect one usage dict per assistant message id.

    An assistant message is split across several records, one per content
    block, each repeating the usage; keeping the last one per id counts it once.

    Args:
        records: The transcript records.

    Returns:
        Message id to its usage dict.
    """
    usage = {}
    for record in records:
        if record.get("type") != "assistant":
            continue
        message = record.get("message") or {}
        if message.get("id") and isinstance(message.get("usage"), dict):
            usage[message["id"]] = message["usage"]
    return usage


def delivered_text(record: dict) -> str:
    """Return the text a parent record delivered to the model as a new turn.

    Newer sessions deliver background reports as a `queued_command`
    attachment; older ones (seen on 2.1.309) as a user message marked
    `isMeta`, so meta records are kept here and filtered in `is_human_prompt`.

    Args:
        record: One parent-session record.

    Returns:
        The attachment prompt or the user message text; empty for tool results
        and every other record.
    """
    attachment = record.get("attachment") or {}
    if attachment.get("type") == "queued_command" and isinstance(attachment.get("prompt"), str):
        return attachment["prompt"]
    if record.get("type") != "user":
        return ""
    content = (record.get("message") or {}).get("content")
    if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
        return ""
    return text_of(content)


def is_report(text: str) -> bool:
    """Tell whether delivered text is a background subagent's report or notice.

    Args:
        text: Output of `delivered_text`.

    Returns:
        True when it carries an agent message or a task notification.
    """
    return "<agent-message from=" in text or "<task-notification>" in text


def is_final_result(record: dict) -> bool:
    """Tell whether a record is a foreground Agent result that holds the report.

    Newer sessions return a stub result that points to a separate
    agent-message; that stub is not the report, the agent-message is.

    Args:
        record: One parent-session record.

    Returns:
        True for a completed Agent result whose text is the report itself.
    """
    result = record.get("toolUseResult")
    if not isinstance(result, dict) or not result.get("agentId") or result.get("status") == "async_launched":
        return False
    text = " ".join(text_of(b.get("content")) for b in blocks_of(record) if b.get("type") == "tool_result")
    return STUB_RESULT not in text


def is_human_prompt(record: dict) -> bool:
    """Tell whether a parent record is a prompt typed by the person.

    Args:
        record: One parent-session record.

    Returns:
        True for a user record whose text is neither a tool result, a report,
        nor a harness injection.
    """
    if record.get("type") != "user" or record.get("isMeta"):
        return False
    text = delivered_text(record).lstrip()
    return bool(text) and not text.startswith("<") and not is_report(text)


class ParentSession:
    """Index of one parent session: Agent calls, hand-backs and turn boundaries.

    Attributes:
        records: The session's records, in file order.
        calls: toolUseId to (record index, the Agent call's input).
        boundaries: Record indexes where an unrelated action starts: an Agent
            call, a hand-back, or a prompt typed by the person.
    """

    def __init__(self, path: Path):
        self.records = read_jsonl(path)
        self.calls: dict[str, tuple[int, dict]] = {}
        self.boundaries: list[int] = []
        for index, record in enumerate(self.records):
            if is_human_prompt(record):
                self.boundaries.append(index)
            for block in blocks_of(record):
                if block.get("type") == "tool_use" and block.get("name") in ("Agent", "Task"):
                    self.calls[block.get("id", "")] = (index, block.get("input") or {})
                    self.boundaries.append(index)
            if self.is_handback(record):
                self.boundaries.append(index)
        self.boundaries.sort()

    @staticmethod
    def is_handback(record: dict) -> bool:
        """Tell whether a record carries a subagent's final report.

        Args:
            record: One parent-session record.

        Returns:
            True for a foreground Agent result or a queued background report.
        """
        if is_final_result(record):
            return True
        return "<agent-message from=" in delivered_text(record)

    def next_boundary(self, start: int) -> int:
        """Find where the parent's reaction to a hand-back ends.

        Hand-backs of a parallel batch arrive back to back; one that follows
        with no parent message in between belongs to the same reaction, so it
        is skipped. Each run of the batch then gets the whole batch's reaction,
        which over-counts per run: the proxy is rough by design.

        Args:
            start: Record index of the hand-back.

        Returns:
            Record index of the next boundary, or the session's length.
        """
        current = start
        for boundary in self.boundaries:
            if boundary <= current:
                continue
            between = self.records[current + 1 : boundary]
            if self.is_handback(self.records[boundary]) and not any(r.get("type") == "assistant" for r in between):
                current = boundary
                continue
            return boundary
        return len(self.records)

    def handback(self, agent_id: str, tool_use_id: str) -> tuple[int, str] | None:
        """Find where a run's report reached the parent.

        Args:
            agent_id: The run's agentId.
            tool_use_id: The Agent call's tool use id.

        Returns:
            (record index, report text), or None when no hand-back is recorded.
        """
        notification = None
        for index, record in enumerate(self.records):
            result = record.get("toolUseResult")
            if is_final_result(record) and result.get("agentId") == agent_id:
                for block in blocks_of(record):
                    if block.get("tool_use_id") == tool_use_id:
                        return index, text_of(block.get("content"))
                return index, text_of((record.get("message") or {}).get("content"))
            text = delivered_text(record)
            if AGENT_MESSAGE.format(agent_id) in text:
                return index, text
            if notification is None and TASK_NOTIFICATION.format(agent_id) in text:
                notification = (index, text)
        return notification

    def review_output_tokens(self, start: int) -> int:
        """Sum the parent's output tokens from a hand-back to the next boundary.

        A rough proxy for what reviewing and fixing the result cost the main
        agent: it stops at the next Agent call, hand-back or typed prompt, and it
        does not see thinking spent elsewhere.

        Args:
            start: Record index of the hand-back.

        Returns:
            The parent's output tokens in that span.
        """
        end = self.next_boundary(start)
        return sum(int(u.get("output_tokens") or 0) for u in usage_by_message(self.records[start + 1 : end]).values())


def harvest_run(meta_path: Path, parents: dict[Path, ParentSession]) -> dict:
    """Build the row for one subagent run.

    Args:
        meta_path: The run's `agent-<id>.meta.json`.
        parents: Cache of parsed parent sessions, keyed by path.

    Returns:
        One row; `errors` lists whatever could not be found.
    """
    errors = []
    meta = json.loads(meta_path.read_text())
    agent_id = meta_path.name.removeprefix("agent-").removesuffix(".meta.json")
    records = read_jsonl(meta_path.with_name(f"agent-{agent_id}.jsonl"))
    if not records:
        errors.append("no transcript")

    session_dir = meta_path.parent.parent
    parent_path = session_dir.with_suffix(".jsonl")
    if parent_path not in parents:
        parents[parent_path] = ParentSession(parent_path)
    parent = parents[parent_path]

    first = next((r for r in records if r.get("cwd")), {})
    assistants = [r for r in records if r.get("type") == "assistant"]
    first_assistant = assistants[0] if assistants else {}
    models = Counter((r.get("message") or {}).get("model") for r in assistants)
    models.pop(None, None)
    timestamps = sorted(r["timestamp"] for r in records if r.get("timestamp"))

    totals = Counter()
    usages = list(usage_by_message(records).values())
    for usage in usages:
        totals["input"] += int(usage.get("input_tokens") or 0)
        totals["cache_creation"] += int(usage.get("cache_creation_input_tokens") or 0)
        totals["cache_read"] += int(usage.get("cache_read_input_tokens") or 0)
        totals["output"] += int(usage.get("output_tokens") or 0)
        totals["thinking"] += int((usage.get("output_tokens_details") or {}).get("thinking_tokens") or 0)
    last = usages[-1] if usages else {}
    context_final = sum(
        int(last.get(key) or 0)
        for key in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
    )
    tools = {}
    for record in assistants:
        for block in blocks_of(record):
            if block.get("type") == "tool_use" and block.get("name") not in HARNESS_TOOLS:
                tools[block.get("id")] = block.get("name")
    tool_names = Counter(tools.values())

    call_index, call = parent.calls.get(meta.get("toolUseId", ""), (None, {}))
    if call_index is None:
        errors.append("no parent call")
    first_user = next((r for r in records if r.get("type") == "user"), {})
    prompt = text_of((first_user.get("message") or {}).get("content")) or str(call.get("prompt") or "")

    found = parent.handback(agent_id, meta.get("toolUseId", ""))
    if found is None:
        errors.append("no hand-back")
    handback_index, report = found if found else (None, "")

    duration = None
    if len(timestamps) >= 2:
        duration = (datetime.fromisoformat(timestamps[-1]) - datetime.fromisoformat(timestamps[0])).total_seconds()

    return {
        "agent_id": agent_id,
        "session_id": session_dir.name,
        "date": timestamps[0][:10] if timestamps else None,
        "cwd": first.get("cwd"),
        "git_branch": first.get("gitBranch"),
        "cc_version": first.get("version"),
        "agent_type": meta.get("agentType"),
        "description": meta.get("description"),
        "spawn_depth": meta.get("spawnDepth"),
        "request_shape": meta.get("requestShape"),
        "finished": meta.get("finished"),
        "model_named": "model" in call if call_index is not None else not meta.get("launchedWithDefaults", False),
        "call_model": call.get("model"),
        "call_effort": call.get("effort"),
        "call_isolation": call.get("isolation"),
        "meta_model": meta.get("model"),
        "requested_model": first_assistant.get("requestedModel"),
        "model_used": models.most_common(1)[0][0] if models else None,
        "effort": first_assistant.get("effort") or meta.get("effort"),
        "worktree": bool(meta.get("spawnedWithWorktree")),
        "prompt_tokens_est": est_tokens(prompt),
        "report_tokens_est": est_tokens(report),
        "review_output_tokens": parent.review_output_tokens(handback_index) if handback_index is not None else None,
        "tokens": dict(totals),
        "tokens_processed": totals["input"] + totals["cache_creation"] + totals["cache_read"] + totals["output"],
        "context_final_tokens": context_final,
        "tool_uses": sum(tool_names.values()),
        "tool_names": dict(tool_names),
        "duration_s": duration,
        "errors": errors,
    }


def clip(text: str, limit: int) -> str:
    """Shorten text to a limit, marking the cut.

    Args:
        text: Any text.
        limit: Maximum characters kept.

    Returns:
        The text, or its head plus a note of how much was cut.
    """
    text = text.strip()
    return text if len(text) <= limit else f"{text[:limit]} [... {len(text) - limit} chars cut]"


def parent_reaction(parent: ParentSession, start: int, max_records: int = 60) -> list[str]:
    """Render what the parent did between a hand-back and the next boundary.

    Args:
        parent: The parent session.
        start: Record index of the hand-back.
        max_records: Cap on the records rendered.

    Returns:
        Markdown lines: the parent's text, its tool calls and their results,
        then the start of whatever opened the next turn.
    """
    end = parent.next_boundary(start)
    lines = []
    seen = set()
    for record in parent.records[start + 1 : min(end, start + 1 + max_records)]:
        for block in blocks_of(record):
            key = json.dumps(block, sort_keys=True)
            if key in seen:  # the same block is often recorded twice
                continue
            seen.add(key)
            kind = block.get("type")
            if record.get("type") == "assistant" and kind == "text":
                lines.append(f"- parent says: {clip(block.get('text', ''), 800)}")
            elif kind == "tool_use":
                lines.append(f"- parent calls {block.get('name')}: {clip(json.dumps(block.get('input')), 300)}")
            elif kind == "tool_result":
                lines.append(f"  - result: {clip(text_of(block.get('content')), 300)}")
    if end < len(parent.records):
        nxt = parent.records[end]
        label = "person types" if is_human_prompt(nxt) else "next boundary"
        lines.append(f"- {label}: {clip(delivered_text(nxt) or json.dumps(blocks_of(nxt))[:300], 400)}")
    return lines


def write_case(meta_path: Path, parents: dict[Path, ParentSession], out_dir: Path) -> Path:
    """Write one sampled run as a case file for the judge.

    Args:
        meta_path: The run's meta file.
        parents: Cache of parsed parent sessions.
        out_dir: Folder for the case files.

    Returns:
        The written case file.
    """
    row = harvest_run(meta_path, parents)
    parent = parents[meta_path.parent.parent.with_suffix(".jsonl")]
    records = read_jsonl(meta_path.with_name(f"agent-{row['agent_id']}.jsonl"))
    first_user = next((r for r in records if r.get("type") == "user"), {})
    prompt = text_of((first_user.get("message") or {}).get("content"))
    found = parent.handback(row["agent_id"], json.loads(meta_path.read_text()).get("toolUseId", ""))
    report = found[1] if found else ""
    numbers = {k: row[k] for k in ("agent_type", "model_used", "effort", "model_named", "tokens_processed", "tool_uses", "duration_s", "prompt_tokens_est", "review_output_tokens")}
    lines = [
        f"# Case {row['agent_id']}",
        "",
        f"Numbers: `{json.dumps(numbers)}`",
        "",
        "## Delegation prompt",
        "",
        clip(prompt, 6000),
        "",
        "## Report handed back",
        "",
        clip(report, 4000),
        "",
        "## What the parent did next",
        "",
        *(parent_reaction(parent, found[0]) if found else ["- no hand-back found"]),
        "",
    ]
    path = out_dir / f"{row['agent_id']}.md"
    path.write_text("\n".join(lines))
    return path


def median(values: list) -> str:
    """Format the median of the non-None values.

    Args:
        values: Numbers, possibly with None.

    Returns:
        The median rounded to an integer, or "-" when there is none.
    """
    present = [v for v in values if v is not None]
    return f"{statistics.median(present):.0f}" if present else "-"


def summary_table(rows: list[dict], key: str) -> list[str]:
    """Render counts and medians of the rows grouped by one field.

    Args:
        rows: The harvested rows.
        key: The row field to group by.

    Returns:
        Markdown lines of one table.
    """
    groups = defaultdict(list)
    for row in rows:
        groups[str(row.get(key))].append(row)
    lines = [
        f"### By {key}",
        "",
        "| value | runs | median processed tokens | median final context | median output | median tool uses | median duration s | median prompt tokens | median review tokens |",
        "| ----- | ---- | ----------------------- | -------------------- | ------------- | ---------------- | ----------------- | -------------------- | -------------------- |",
    ]
    for value, group in sorted(groups.items(), key=lambda item: -len(item[1])):
        lines.append(
            f"| {value} | {len(group)} | {median([r['tokens_processed'] for r in group])} "
            f"| {median([r['context_final_tokens'] for r in group])} "
            f"| {median([r['tokens'].get('output') for r in group])} | {median([r['tool_uses'] for r in group])} "
            f"| {median([r['duration_s'] for r in group])} | {median([r['prompt_tokens_est'] for r in group])} "
            f"| {median([r['review_output_tokens'] for r in group])} |"
        )
    return lines + [""]


def write_summary(rows: list[dict], path: Path) -> None:
    """Write the summary markdown.

    Args:
        rows: The harvested rows.
        path: Where to write it.
    """
    errors = Counter(error for row in rows for error in row["errors"])
    lines = [
        "# Subagent runs summary",
        "",
        f"Runs: {len(rows)}. Dates: {min(r['date'] or '' for r in rows)} to {max(r['date'] or '' for r in rows)}.",
        f"Rows with a gap: {sum(1 for r in rows if r['errors'])} ({dict(errors) or 'none'}).",
        "Processed tokens sum every request of the run (cache reads included); final context is the last request's size, the harness's `totalTokens`.",
        "Prompt and report tokens are estimated from characters; review tokens are a rough proxy.",
        "",
    ]
    for key in ("agent_type", "model_used", "effort", "model_named", "spawn_depth", "request_shape", "cwd"):
        lines += summary_table(rows, key)
    path.write_text("\n".join(lines))


def main() -> None:
    """Harvest every saved subagent run and write the rows and the summary."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--projects", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--out", type=Path, default=Path.home() / ".cache" / "subagent-audit")
    parser.add_argument("--cases", nargs="+", metavar="AGENT_ID", help="write case files for these runs instead of harvesting")
    args = parser.parse_args()

    metas = sorted(args.projects.glob("*/*/subagents/agent-*.meta.json"))
    parents: dict[Path, ParentSession] = {}
    if args.cases:
        by_id = {m.name.removeprefix("agent-").removesuffix(".meta.json"): m for m in metas}
        missing = [agent_id for agent_id in args.cases if agent_id not in by_id]
        if missing:
            raise SystemExit(f"no meta file for: {', '.join(missing)}")
        case_dir = args.out / "cases"
        case_dir.mkdir(parents=True, exist_ok=True)
        for agent_id in args.cases:
            print(write_case(by_id[agent_id], parents, case_dir))
        return
    rows = [harvest_run(meta, parents) for meta in metas]

    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "runs.jsonl").open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    write_summary(rows, args.out / "summary.md")
    print(f"meta files: {len(metas)}, rows: {len(rows)}, rows with a gap: {sum(1 for r in rows if r['errors'])}")
    print(f"wrote {args.out / 'runs.jsonl'} and {args.out / 'summary.md'}")


if __name__ == "__main__":
    main()
