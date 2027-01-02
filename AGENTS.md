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

Use the [template](.github/PULL_REQUEST_TEMPLATE.md) and
[writing guide](https://github.com/apache/hugegraph/blob/master/docs/CONTRIBUTING.md#write-the-pr-description)
to describe the problem, decision, trade-off and verification results.
End with one line for **Impact** and **Docs**. For test-only
PRs, lead with the corrected expectation and say whether production behavior changes.
Label any forced mock results or show only what you measured.

Every PR except a typo-only fix must include **both** under **Main Changes**.

- A compact Unicode diagram in a fenced `text` block. Aim for about 32 columns
  for short diagrams. Preview at 360 px with images hidden.
- An inline image with descriptive alt text. Put the key comparison early.
  Prefer a GIF when motion explains the change more clearly than stills, as
  in [apache/hugegraph#3653](https://github.com/apache/hugegraph/pull/3653). Make the first
  frame clear on its own. Keep the outcome visible or label intermediate values
  so readers can join mid-loop. Do not use Graphviz or chains of text boxes.

Both views can cover the same step. Check alignment, image loading and accuracy
against the latest diff before requesting review.

## Formatting

- Code and fenced snippets: at most 120 characters; Java Checkstyle enforces this.
- `.editorconfig` provides editor defaults. Markdown uses a 160-character visual guide without forced wrapping.
- Preserve third-party LICENSE/NOTICE text; line-width rules do not apply to it.
