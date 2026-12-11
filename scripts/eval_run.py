import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from app.ask import ask

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUESTIONS = ROOT / "eval" / "questions.json"


def load_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("questions file must be a JSON array")
    return data


def top_score(result: dict) -> float | None:
    sources = result.get("sources") or []
    if not sources:
        return None
    return float(sources[0]["score"])


def check_case(case: dict, result: dict) -> tuple[bool, str]:
    expect_refused = bool(case["expect_refused"])
    refused = bool(result["refused"])
    if refused != expect_refused:
        return False, f"refused={refused}, expected {expect_refused}"

    if expect_refused:
        return True, "refused as expected"

    needles = case.get("answer_contains_any") or []
    if needles:
        answer_lower = (result.get("answer") or "").lower()
        if not any(n.lower() in answer_lower for n in needles):
            return False, f"answer missing any of {needles!r}"

    min_score = case.get("min_top_score")
    if min_score is not None:
        score = top_score(result)
        if score is None or score < float(min_score):
            return False, f"top_score={score}, need>={min_score}"

    return True, "ok"


def run_all(cases: list[dict]) -> list[dict]:
    rows = []
    for case in cases:
        q = case["question"]
        label = case.get("id", q[:40])
        print(f"--- {label} ---", flush=True)
        result = ask(q)
        passed, note = check_case(case, result)
        rows.append(
            {
                "id": case.get("id", q[:40]),
                "question": q,
                "pass": passed,
                "note": note,
                "refused": result["refused"],
                "top_score": top_score(result),
                "answer_preview": (result.get("answer") or "")[:120],
            }
        )
    return rows


def print_table(rows: list[dict]) -> None:
    passed = sum(1 for r in rows if r["pass"])
    total = len(rows)
    print(f"\n{passed}/{total} passed\n")
    for r in rows:
        mark = "PASS" if r["pass"] else "FAIL"
        score = r["top_score"]
        score_s = f"{score:.3f}" if score is not None else "-"
        print(f"{mark}  {r['id']}  refused={r['refused']}  top={score_s}  {r['note']}")
        if not r["pass"]:
            print(f"       q: {r['question']}")
            print(f"       a: {r['answer_preview']}")


def write_report(path: Path, rows: list[dict], questions_path: Path) -> None:
    passed = sum(1 for r in rows if r["pass"])
    total = len(rows)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Eval results",
        "",
        f"Last run: {ts}",
        f"Questions file: `{questions_path.relative_to(ROOT).as_posix()}`",
        f"Score: **{passed}/{total}** passed",
        "",
        "Run again from repo root (venv on, `PYTHONPATH` set):",
        "",
        "    python scripts/eval_run.py",
        "",
        "| id | pass | refused | top score | note |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        mark = "yes" if r["pass"] else "no"
        score = r["top_score"]
        score_s = f"{score:.3f}" if score is not None else ""
        note = r["note"].replace("|", "\\|")
        lines.append(
            f"| {r['id']} | {mark} | {r['refused']} | {score_s} | {note} |"
        )
    lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RAG ask() checks from eval/questions.json")
    parser.add_argument(
        "--questions",
        type=Path,
        default=DEFAULT_QUESTIONS,
        help="path to JSON question list",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="write markdown table to this path (e.g. docs/EVAL_RESULTS.md)",
    )
    args = parser.parse_args()

    cases = load_cases(args.questions)
    rows = run_all(cases)
    print_table(rows)

    if args.report:
        write_report(args.report, rows, args.questions)

    if not all(r["pass"] for r in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()