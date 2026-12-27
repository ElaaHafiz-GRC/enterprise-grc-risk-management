# Enterprise risk committee

## Business question

Should Procurement accept the supplier exposure after the transfer review?

## Walkthrough

Select risk 1. Move residual likelihood from 4 to 2 and try to accept. Lower it to 1, enter an accountable owner and rationale, then accept. Close the action. Check the linked evidence and retest. Set appetite to 4 and verify that acceptance requires review.

## Decision logic

Inherent likelihood × impact is 20. Remaining likelihood × unchanged impact gives 10 then 5. Above 9 exceeds delegated authority. Above the default ceiling of 13 escalates to executives. The initial ceiling is appetite plus four capped at 25. Each matrix counts risks exactly once. Low is 1–7, moderate 8–14 and high 15–25. The owner department determines policy. Treatment, remediation closure and test outcomes never zero a risk.

## Challenge the conclusion

Acceptance is a simulated decision. Scores are ordinal. Control associations use synthetic department and threat relationships. A listed control only suggests evidence to investigate. No eliminated-risk status is inferred.

## References

[NIST CSF 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) · [ISO 27001](https://www.iso.org/standard/27001) · [ISO 27002 identifier preview](https://cdn.standards.iteh.ai/samples/75652/f9b90f856c0d4c3dbef74cf67374d1c5/ISO-IEC-27002-2022.pdf) · [AICPA criteria](https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022)

References identify relevant subject matter. The policy thresholds, scoring weights, record associations and scenarios are original illustrations. They do not constitute framework equivalence or an assurance opinion.

## Reproduce

Run the [setup and tests](README.md). [Workspace implementation](workspace.tsx) · [Persistent register logic](domain.py) · [Scenario assertions](scenario_test.py) · [Example deliverable](case-report.pdf)
