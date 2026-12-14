---
name: data-engineering-exam
description: Solve practical programming and data engineering examination problems in Antigravity using Python, Beautiful Soup, JMESPath, Polars, basic software design, and introductory Machine Learning. Use at the start of any exam problem or when executing PLAN.md within the 15-minute limit.
---

# Data Engineering Exam — Problem Solving Skill (Antigravity)

## 1. Purpose

This skill defines the operational procedure for solving practical examination problems in **Antigravity** within a strict time limit of **15 minutes**.

The objective is to turn `PLAN.md` (and/or the exam prompt) into a correct, functional, academically compliant, verifiable, and easily defendable solution.

Prioritize:

1. Reading and honoring `PLAN.md` as the implementation contract.
2. Understanding the real input data before writing extraction or transformation logic.
3. Correctness and simplicity.
4. Strict academic compliance (course scope only).
5. Real execution and output verification.
6. Clear oral defense preparation for the student.

Do not overengineer.

## 2. Initial Problem & `PLAN.md` Analysis

1. Check if `PLAN.md` in the project root has been filled out by the student.
   - If `PLAN.md` is complete, treat its Objective, Requirements, Input, Expected Output, Implementation Plan (function names/signatures), Constraints, and Acceptance Criteria as the authoritative contract.
   - If `PLAN.md` still has empty placeholders or the student pastes a raw exam prompt, extract the structure below and help finalize `PLAN.md` quickly before coding:

| Element | Description |
|---|---|
| Objective | What must be accomplished? |
| Input | What URLs, files, JSON, HTML, or datasets are provided? |
| Processing | What transformations, queries, filters, or models are required? |
| Output | What file, schema, or printed output must be generated? |
| Constraints | Language, type hints, allowed libraries, naming, sorting, etc. |

Classify gaps carefully:
- Never invent input values, HTML selectors, JSON keys, or column names without inspecting the actual source.
- Ask at most one concise clarifying question if a critical requirement is ambiguous; otherwise state your assumption clearly and proceed.

## 3. Skill Activation (`.agents/skills/`)

Before implementing, check `.agents/skills/` and read the `SKILL.md` file(s) matching the problem domain (e.g., `web-scraping-bs4`, Polars, JMESPath, Regex, Machine Learning) so the implementation uses the exact idioms and libraries taught in the course.

## 4. Solution Design

Follow the top-down design in `PLAN.md` (Section 5). If no function signatures are specified yet, propose a minimal set using this format:

```text
1. load_or_fetch_input(...) -> ...
   Responsibility: Obtain raw data from the source.

2. transform_or_extract(...) -> ...
   Responsibility: Parse, filter, query, or aggregate data.

3. export_or_report(...) -> ...
   Responsibility: Write output file or print summary.

4. main() -> None
   Responsibility: Coordinate execution end-to-end.
```

Rules:
- Use simple, easy-to-defend Type Hints on every function signature (`str`, `dict`, `list[dict]`, `tuple`, `pl.DataFrame`, `Path`, `None`; avoid complex nested unions).
- Write all identifiers (variables, constants, functions, methods, classes) in **Spanish** (keep `main()` as entry point).
- **Omit docstrings (`"""..."""`)** in the code; explain internal function logic in the **Guía Rápida**.
- Give each function a single clear responsibility.
- Avoid unnecessary classes, design patterns, factory layers, or abstractions.

## 5. Technology Selection (Course Scope Only)

Select only the tools needed for the problem:

- **Python**: control flow, functions, dicts/lists/sets/tuples, comprehensions, `re`, `json`, `pathlib`, exception handling.
- **Beautiful Soup (`bs4`)**: HTML parsing with `"html.parser"`, `find()`, `find_all()`, `select()`, `select_one()`, `get_text()`, attribute access, sibling/parent navigation.
- **JMESPath**: JSON querying (`jmespath.search(...)`) with field selection, nested access, list projections, filters, and multi-select hashes/lists.
- **Polars**: `DataFrame` (and `LazyFrame` only when warranted), `read_csv()`, `read_json()`, `select()`, `filter()`, `with_columns()`, `group_by().agg()`, `join()`, `sort()`, `cast()`, `fill_null()` / `drop_nulls()`, `unpivot()` / `pivot()`, `write_csv()`. **Do not use pandas.**
- **Basic Machine Learning (`scikit-learn`)**: features `X` vs target `y`, `train_test_split`, `DecisionTreeClassifier`, `cross_validate`, `confusion_matrix`, `accuracy_score`. Do not introduce neural networks or out-of-scope algorithms unless explicitly required.

## 6. Implementation Procedure

1. Inspect the real input first (fetch sample HTML/JSON or inspect CSV headers/types via a quick terminal command).
2. Implement cleanly in `src/examen_final/__init__.py` (or the file specified in `PLAN.md`).
3. Keep code readable, modular, and free of duplicated logic.
4. Handle obvious edge cases (missing tags/attributes, null values, numeric string cleaning, empty results, missing output parent directories).
5. Respect all constraints in `PLAN.md` (e.g., code language, column names, types, sorting order).

## 7. Real Validation Procedure

Never claim code works without running it in the terminal and inspecting the actual result.

1. Run the script (`uv run examen-final` or `python ...`).
2. Check exit code, stdout, and generated output files (e.g., read back `data/processed/*.csv` or check `df.schema`, `df.shape`, `df.head()`).
3. Verify every Acceptance Criterion in `PLAN.md`:
   - Expected columns and data types match.
   - Sorting, filtering, and aggregation values are accurate.
   - No out-of-syllabus libraries or unrequested behavior were added.
4. If an error occurs, diagnose the root cause from real output, fix it, and re-run until verified.

## 8. Guía Rápida y Defensa Oral

After validation passes, always conclude with a brief, structured **Guía Rápida** (in Spanish) covering:

1. **Flujo general**: how data moves from input to output.
2. **Qué hace internamente cada función**: step-by-step internal explanation of every function (replacing code docstrings).
3. **Librerías y expresiones clave**: why `bs4` / `jmespath` / `polars` / `sklearn` methods were chosen and how regex, CSS selectors, Polars expressions, or JMESPath filters work.
4. **Casos borde y supuestos**: how nulls, missing elements, or data-type conversions were handled.

## 9. Time Optimization (15-Minute Budget)

| Stage | Target Time |
|---|---|
| Read `PLAN.md` + inspect real input | 0–2 min |
| Confirm/refine minimal design | 2–3 min |
| Implement solution | 3–9 min |
| Execute & validate real output | 9–12 min |
| Present oral defense summary | 12–15 min |

If time is tight: deliver a clean, working, validated core solution first; skip optional extras.

## Final Principle

Optimize for the simplest correct, readable, academically compliant, and 100% defendable solution that passes all acceptance criteria in `PLAN.md` within 15 minutes.
