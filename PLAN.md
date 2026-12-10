# PLAN.md — [Problem Title]

## 1. Objective

[1–2 sentences: What data source is used, what processing/extraction/model is applied, and what final output must be produced.]

## 2. Requirements

- [Requirement 1: e.g., Retrieve or load input data from ...]
- [Requirement 2: e.g., Parse / query / filter / transform ...]
- [Requirement 3: e.g., Organize into a Polars DataFrame / train & evaluate model ...]
- [Requirement 4: e.g., Sort / aggregate / export result to ...]

## 3. Input

- **Source:** [URL, local file path in `data/raw/...`, or inline data]
- **Format:** [HTML / JSON / CSV / Python dict / dataset]
- **Relevant fields / structure:**
  - [Field / element 1]
  - [Field / element 2]

*(Inspect the actual input structure before defining selectors, JMESPath queries, or column transformations.)*

## 4. Expected Output

[Describe the output artifact, e.g., a CSV file saved to `data/processed/<name>.csv` or console metrics/summary.]

| Column / Field | Type | Description |
|---|---|---|
| `[col_1]` | `[String / Int64 / Float64 / Datetime]` | [Brief description] |
| `[col_2]` | `[String / Int64 / Float64 / Datetime]` | [Brief description] |

- **Ordering / Grouping / Format rules:** [e.g., Sorted by `col_2` descending; no nulls]

## 5. Implementation Plan

Top-down design in `src/examen_final/__init__.py`:

1. `[step_1_load_or_fetch](source: str) -> [str | dict | pl.DataFrame]`
   - [Responsibility: e.g., Retrieve HTML/JSON or load raw CSV.]

2. `[step_2_parse_or_extract](raw_data: ...) -> [BeautifulSoup | list[dict] | ...]`
   - [Responsibility: e.g., Parse HTML or query JSON with JMESPath.]

3. `[step_3_transform_or_process](data: ...) -> [pl.DataFrame | ...]`
   - [Responsibility: e.g., Clean, cast, filter, group, or sort data.]

4. `[step_4_export_or_report](result: ..., output_path: Path) -> None`
   - [Responsibility: e.g., Export DataFrame to CSV or print summary/metrics.]

5. `main() -> None`
   - Coordinate the execution from the command line.

## 6. Constraints

- Write all code in English *(adjust if the prompt requires Spanish identifiers/output)*.
- Use Type Hints in all function signatures.
- Give each function a single responsibility.
- Use only authorized course technologies: [Python / Beautiful Soup / JMESPath / Polars / basic scikit-learn].
- Avoid unnecessary external dependencies (no `pandas`) and over-engineering.
- Do not invent selectors, JSON keys, column names, or data before inspecting the actual input.
- Keep the implementation simple, readable, and defendable.

## 7. Acceptance Criteria

- [ ] [Criterion 1: e.g., All expected records/fields are extracted without errors.]
- [ ] [Criterion 2: e.g., Output DataFrame has exact columns and types (`col_1`, `col_2`).]
- [ ] [Criterion 3: e.g., Filtering, aggregation, and sorting match the prompt.]
- [ ] [Criterion 4: e.g., Output file is generated at `data/processed/...` and verified.]
- [ ] [Criterion 5: e.g., Program executes cleanly from CLI via `main()`.]
