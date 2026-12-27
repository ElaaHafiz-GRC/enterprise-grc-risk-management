# Enterprise GRC & risk management

**Which exposures exceed departmental appetite, and which control gaps should the risk committee fund first?**

**[Live Demo](https://elaahafiz-grc.github.io/enterprise-grc-risk-management/)** · [Offline HTML](docs/index.html) · [Example executive PDF](example.pdf) · [Mobile view](mobile.png) · [Original lab](README-v1.md)

Open the self-contained demo locally by downloading `docs/index.html` and opening it in a browser. GitHub file view displays source.

The public demo runs entirely in your browser with synthetic records. Review flags are temporary. Use the local FastAPI edition to edit source records and save revisions.

![Running application dashboard](dashboard.png)

## Case study

Northstar Paper is fictional. This exercise uses synthetic data to demonstrate a decision process.

**Skills demonstrated** — Risk quantification, appetite thresholds, departmental assessments, control testing, privacy and AI oversight

A supplier-sharing review leaves Procurement with a 20-point residual risk against a limit of 9. Select Procurement in the chart, inspect the exposure and escalate the decision. In the local version reduce the remaining likelihood to 2. The new score of 10 is still above appetite. Verify the evidence before reducing it again.

## Snapshot findings

15 of 50 risks exceed appetite, while only five meet the high-risk threshold. The difference matters. A moderate score can exceed a department’s mandate even as the portfolio average falls from 9.9 to 8.1.

**Recommended next step** — Fund recovery and access improvements where impact and local thresholds justify action. Ask whether a falling average hides severe exposures or changes in the assessed population.

These results describe the bundled synthetic exercise. Time-based values can change on local refresh or rebuild.

## Guided review

1. Use the summary and chart to identify the largest concentration. Select a nonempty bar to inspect its records.
2. Open a record, inspect the fields and set an analyst disposition. Close the detail pane. Export JSON to retain the full filtered selection with decisions.
3. Export the PDF to brief a stakeholder. It summarizes the portfolio and up to seven priority records from the selection. Reset the demo to clear the review.
4. For changes to the underlying records, run the local service below. Save a change and reopen the record to inspect revision history.

## How to interpret the metrics

Residual score = impact × residual likelihood. Breaches use a strict greater-than comparison with the department limit. Owner on a risk denotes the department. Unlisted departments use a flagged default limit of 10. The two previous quarters are fixed synthetic observations for the original 50 risks. Current includes subsequent additions. The 100 control assessments represent ten illustrative reference pairs across ten departments, not 100 distinct standards. The threshold tab changes the comparison without rewriting risk history.

The analysis and demo fixtures are in [domain.py](domain.py). Reference material is provided for context. Local scoring choices and illustrative mappings have no official standing.

[NIST CSF 2.0, Appendix A](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) · [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) · [ISO/IEC 27002:2022 contents, identifiers and topic names](https://cdn.standards.iteh.ai/samples/75652/f9b90f856c0d4c3dbef74cf67374d1c5/ISO-IEC-27002-2022.pdf)

## Architecture

```mermaid
flowchart LR
  UI[React and TypeScript] --> API[FastAPI validation]
  API --> Rules[Python analysis]
  API --> DB[(SQLite and revisions)]
  Fixtures[Synthetic fixtures] --> Rules
  Rules --> Snapshot[Build-time snapshot]
  Snapshot --> Static[Isolated HTML demo]
```

The browser demo has no backend or network dependency. It uses a build-time snapshot. Review flags live in the current tab and disappear on reload. Reset clears those flags and filters. The full-stack edition supports validated edits, optimistic version checks, transactional revisions and recalculation. Review flags remain temporary in both editions. V2 defaults to `portfolio-v2.sqlite`, leaving the original database alone. Use a new LAB_DB path for a separate exercise. Do not reuse a V1 file.

## Installation

Use Python 3.12 in a fresh activated virtual environment and Node 24 or newer with npm. From the repository root run

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn server:app --host 127.0.0.1 --port 8911
```

Open http://127.0.0.1:8911. The build uses Python to generate the browser snapshot directly from the fixtures. It does not export your SQLite database.

## Tests and evidence

```sh
python -m pytest -q
python -m playwright install chromium
python capture.py
python verify_demo.py
```

Local Windows result — 7 passed, 1 warning in 19.82s. The Starlette test client emitted a deprecation warning. Both Chromium scripts passed. The local review also ran axe-core on the initial browser dashboard and parsed the downloaded PDF. The CI workflow repeats the build, pytest and browser scripts. [View GitHub Actions runs](https://github.com/ElaaHafiz-GRC/enterprise-grc-risk-management/actions/workflows/verify.yml). Running the scripts regenerates screenshots and the PDF.

## Boundaries and authorship

Ordinal scores simplify uncertainty. A closed action does not erase exposure. ISO Annex A identifiers are contextual suggestions and do not establish equivalence with CSF outcomes.

Synthetic, single-user loopback exercise only. No login, tenant isolation, tamper-proof history, live enforcement or assurance opinion. Keep sensitive information out of forms and downloads. PDF output uses a short ASCII summary. Use JSON for full text. The portfolio was developed with AI assistance for implementation, documentation, fixtures and testing. It represents a simulated case study and makes no claim of employment, audit authority or certification.
