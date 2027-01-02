# Repository notes

- `computer/`: Java 17 / Maven 3.6.3+; `vermeer/`: Go 1.23+.
- Keep Computer, Commons, Client and Loader versions tied to `${revision}`.
- Maven resolves Central first, then Apache staging; no stage profile or CI settings switch is needed.

## Computer checks

- Run Maven from `computer/`; test profiles are `unit-test` and `integrate-test`.
- Both suites use external services. Reproduce setup from `.github/workflows/computer-ci.yml` and `computer-dist/src/assembly/travis/`.
- CI tests Server `1.7.0` and `latest`; HDFS uses the Apache Hadoop 3.5.0 Docker image.
- Java processes embedding Computer need `--add-opens=java.base/java.io=ALL-UNNAMED` and `--add-opens=java.base/java.lang=ALL-UNNAMED`.
  The launcher and Surefire already supply them.
- K8s CRD classes are generated; build `computer-k8s-operator` before dependent modules and avoid editing generated sources.
- After dependency changes, regenerate `computer-dist/scripts/dependency/known-dependencies.txt` with its sibling script and update `computer-dist/release-docs/`.

## Vermeer

- First setup: `make init`; UI changes require `make generate-assets`.
- See `vermeer/AGENTS.md` for module-specific guidance.

## PR descriptions

Keep PR titles in English, including in localized previews. Preserve code, queries and identifiers.

Use the [template](.github/PULL_REQUEST_TEMPLATE.md) and [writing guide](https://github.com/apache/hugegraph/blob/master/docs/CONTRIBUTING.md#write-the-pr-description).
Open with a plain-language example of the feature, trigger, result and consequence.
Distinguish illustrative examples from reproductions.
For tests, explain the corrected expectation and whether production behavior changes.

Turn raw data into knowledge reviewers can use. Start from the behavior that
must hold. Explain why the old approach fails and why this choice addresses it.
In verification, lead with a **conclusion**. Use short Markdown bullets or a
compact comparison table to show which observation would catch the regression,
what the control rules out and which important risk remains untested.
Distinguish measured results from predictions and label forced mock outcomes.
Keep key evidence visible. Fold long details in a closed `<details>` with a clear `<summary>`.
Omit CI summaries, formatting checks, hashes, job IDs, logs and publishing notes.
Use current defaults unless another configuration matters or is required.
End with one line for **Impact** and **Docs**.

Every PR except a typo-only fix must include **both** under **Main Changes**.

- A compact Unicode diagram in a fenced `text` block. Draw the relationship
  that explains the result. Use timelines for timing, aligned comparisons for
  changes, and trees only for genuine branches. Aim for about 32 columns for
  short diagrams. Preview at 360 px with images hidden.
- One or more inline images with descriptive alt text. Lead with the highest-risk decision.
  Use multiple images when one view would omit an independent mechanism or crowd
  the comparison. Keep interacting steps together. Use prose or a table for simple facts.
  Prefer a GIF when motion explains the change more clearly than stills, as
  in [apache/hugegraph#3653](https://github.com/apache/hugegraph/pull/3653). Make the first
  frame clear on its own. Keep the outcome visible or label intermediate values
  so readers can join mid-loop. Do not use Graphviz or chains of text boxes.

Before requesting review, check rendering and accuracy against the latest diff.
For complex or unfamiliar changes, ask a fresh read-only reviewer when available.
Give them the finished draft and images first. Can they explain the problem,
decision, evidence and limits? Then compare their reading with the diff and
test evidence. Fix material gaps before publishing.

## Formatting

- Code and fenced snippets: at most 120 characters; Java Checkstyle enforces this.
- `.editorconfig` provides editor defaults. Markdown uses a 160-character visual guide without forced wrapping.
- Preserve third-party LICENSE/NOTICE text; line-width rules do not apply to it.
