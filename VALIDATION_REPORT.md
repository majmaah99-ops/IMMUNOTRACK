# IMMUNOTRACK 2.0 — Validation Report (Draft)

**Project:** IMMUNOTRACK 2.0 — Exploratory Immune Trend Monitoring and Decision Support  
**Team:** Jahiz AI  
**Report date:** 29 November 2026  
**Version:** Draft v0.1 — internal technical review; not independently certified or clinically validated  
**Scope:** Source-level software unit tests, research-data provenance, operational build evidence, and outstanding evaluation tasks  
**Development branch:** `development-2.1` (post-event work). This document is **not evidence of the NASA Space Apps submission package**.

> **Executive finding:** The prototype implements a deterministic, inspectable NLR calculation and experimental rule-based trend interpretation. Its latest observed production build completed **27/27 automated Node.js unit tests with 0 failures**, followed by a successful Vite build and Render deployment. This is evidence of the *covered software behaviors*, **not** of diagnostic performance, laboratory measurement accuracy, clinical benefit, NASA flight qualification, or Global Awards eligibility. Several major validation milestones remain open.

## 1. Scope and system under test

The application is a React/Vite browser prototype with three visibly separated views:

1. **Simulation:** synthetic astronaut scenarios A (no demo trend alert), B (experimental trend review), and C (insufficient or unverified readings).
2. **Manual Input:** date-stamped, user-entered ANC and ALC values; unit selection; provisional NLR trend; temporary in-memory history and CSV export. **Entered means format-checked, not device-verified**. Do not use real identifiable patient data.
3. **NASA Research:** a standalone descriptive panel containing four C001 Inspiration4 CBC observations **attributed to** NASA OSDR OSD-569 via a public third-party mirror. These observations are **not** imported into the simulation or manual baselines.

The core is an interpretable **JavaScript rules engine, not a trained machine-learning model**. No real device connection, medical diagnosis, treatment recommendation or autonomous clinical workflow is implemented.

**Primary code evidence**

- [`src/immuneEngine.js`](../src/immuneEngine.js) — NLR, baseline, trend and insufficient-data rules
- [`src/scenarios.js`](../src/scenarios.js) — three explicitly synthetic scenarios
- [`src/manualInput.js`](../src/manualInput.js) — units, dates, source labels, export
- [`src/ManualPanel.jsx`](../src/ManualPanel.jsx) — manual-input interface
- [`src/nasaEvidence.js`](../src/nasaEvidence.js) — NASA-attributed descriptive observations and provenance
- [`README.md`](../README.md) — study links, intended use, limitations and roadmap

## 2. Automated test execution — observed result

| Item | Recorded result |
|---|---|
| Source of execution evidence | Render production deployment logs, 29 Nov 2026 |
| Tested production commit | [`3279433eb1718d61b99a25617679d3e7ed6414ed`](https://github.com/majmaah99-ops/IMMUNOTRACK/commit/3279433eb1718d61b99a25617679d3e7ed6414ed) (`main`) |
| Render deploy ID | `dep-dc60cvq9lscs73ftmkvg` |
| Render build ID | `bld-dc60cvq9lscs73ftml00` |
| Framework | Node built-in test runner (`node --test src/*.test.js`), then Vite production build |
| Test outcomes | **27 tests / 27 passed / 0 failed** |
| Build outcome | Vite build successful; Render deployment status **live** at 2026-11-29 11:03:41 UTC |
| Independent rerun for this document | **Not performed.** This report reviews the checked-in tests and recorded build logs. |

**Automated suite breakdown:** `src/immuneEngine.test.js` **14** named tests, `src/manualInput.test.js` **9**, `src/nasaEvidence.test.js` **4**; **27 total**. These are *test cases*, not 27 distinct clinical samples or 27 medical validation scenarios.

**Reproduce from an available source checkout:**

```bash
npm install
npm test
npm run build
```

The `prebuild` package script also runs `npm test` automatically. Record the operating system, Node version, exact commit and command output when conducting the next independent run. The `development-2.1` report branch contains additional documentation; the cited passing run was for the specified **production** commit rather than a separate execution of the report branch.

## 3. C1–C6 validation matrix

| ID | Objective | Existing verifiable evidence | Current status | Evidence required to close |
|---|---|---|---|---|
| **C1** | Arithmetic and unit correctness | Unit tests check `4/2 = 2`, zero/negative/invalid denominator handling, median baseline, unit normalization (`10³/µL` to `cells/µL`), and NLR recomputation for four hard-coded CBC rows. | **Partially covered by unit tests** | Independent reference calculations, numerical edge cases, documented units/tolerances and reproducible fixtures |
| **C2** | Quality and bad-input handling | Tests cover missing or unverified samples, fewer than three reference readings, latest missing reading, trend interruption, malformed dates, duplicate date/phase, ordering and CSV labeling. | **Partially covered by unit tests** | Larger fault-injection matrix, conflicting timestamps, unsupported units, device-level quality metadata, stress/boundary cases |
| **C3** | False-alert behavior | Tests confirm the designed rule activates for synthetic B and does not activate for synthetic A, or when trend data are insufficient in C. | **NOT statistically evaluated** | Prespecified independent labeled corpus, confusion matrix, false-alert rates with uncertainty; **do not report clinical sensitivity/specificity from synthetic fixtures** |
| **C4** | Explanation comprehension | The interface exposes status, rule explanations, and suggested next actions. | **NOT usability tested** | User protocol, participant sample, comprehension questions, observed misunderstandings and results |
| **C5** | Decision-support benefit | A client-side workflow exists, but no controlled before/after or comparative task study is recorded. | **NOT measured** | Predefined comparable tasks, baseline condition, time/error data and reproducible analysis |
| **C6** | Browser/mobile acceptance | Render production build succeeds. UI has responsive styles and manual-input controls. | **NOT comprehensively tested in a browser** | Documented desktop/mobile browser matrix, screenshots/video, record insertion/deletion, CSV download, section switching, keyboard accessibility and offline scenario |

**Meaning of “partial”:** Passing source-level tests supports specified program logic only. It does **not** establish a broad clinical, hardware, device accuracy, security, user-study, or browser-compatibility claim.

## 4. Deterministic algorithm — what can be demonstrated

### 4.1 NLR and individual baseline

`NLR = absolute neutrophil count / absolute lymphocyte count`, provided both are finite and the lymphocyte count is positive. NLR has no units if the numerator and denominator have matching units.

The reference baseline is the **median of at least three eligible measurements** for the same synthetic scenario or the same manual testing session. The demo does not substitute a population-wide reference interval or another astronaut's NASA research samples.

### 4.2 Provisional trend rule

A research-only **REVIEW TREND** label is produced when **both** conditions hold:
- the latest eligible NLR is at least **18% above** that scenario's own median reference; and
- the **three latest monitoring samples** are all eligible and strictly increasing.

For manual input, the label becomes **PROVISIONAL TREND REVIEW** and the input's accuracy is explicitly unverified.

The application returns **INSUFFICIENT DATA** if the baseline is insufficient/non-positive, no monitoring data exist, the latest reading is unusable, or **more than 35%** of monitoring data are missing or flagged unusable. A rule that does not fire means **no demo trend alert**, not that the person is healthy.

The 18%, 35%, three-reading and any sleep-context settings were selected for **demonstration**. They have **not** been optimized or validated as NASA, medical, or clinical thresholds. Reported sleep in synthetic cases is context only and **does not cause** the trend label or prove a causal relationship.

### 4.3 Scenario acceptance checks

| Scenario | Synthetic setup | Expected automated output | Covered test |
|---|---|---|---|
| A | Relatively stable eligible values | `stable` / `NO DEMO TREND ALERT` | Yes |
| B | Rising NLR satisfying both demo rules | `review` / `REVIEW TREND` | Yes |
| C | Missing/unverified monitoring measurements | `insufficient` / `INSUFFICIENT DATA` | Yes |
| Manual rising example | Three baseline points, rising monitoring entries | `review` / `PROVISIONAL TREND REVIEW` | Yes |
| Manual invalid latest | Latest follow-up flagged unusable | `insufficient` | Yes |

## 5. NASA-attributed research data — separate verification track

The panel presently transcribes these **four observations for C001**, from a publicly hosted third-party mirror of the transformed OSD-569/LSDS-7 CBC source:

| Sample | Phase | Neutrophils (cells/µL) | Lymphocytes (cells/µL) |
|---|---|---:|---:|
| `C001_whole-blood_L-92_cbc` | Preflight L-92 | 2,349 | 2,241 |
| `C001_whole-blood_L-44_cbc` | Preflight L-44 | 2,998 | 1,859 |
| `C001_whole-blood_L-3_cbc` | Preflight L-3 | 3,570 | 2,667 |
| `C001_whole-blood_R+1_cbc` | Postflight R+1 | 2,685 | 1,640 |

The code calculates NLR from these counts and a **preflight-only within-C001 median** for descriptive comparison. Test coverage checks consistent sample identifiers, arithmetic, and that provenance **explicitly remains unverified**. This is **not** a longitudinal in-flight time series, external clinical reference range, or demonstration of spaceflight causation.

- Original study: https://osdr.nasa.gov/bio/repo/data/studies/OSD-569
- Public mirror: https://github.com/ibeastmanish/ASCLEPIUS/blob/main/data/raw/LSDS-7_Complete_Blood_Count_CBC_TRANSFORMED.csv
- Mirror manifest: https://github.com/ibeastmanish/ASCLEPIUS/blob/main/data/manifest.json

**Outstanding critical check:** Obtain the **primary NASA-hosted original**; verify file identity, relevant columns, units and four rows against the mirror; compute hashes of the obtained source(s) and retain evidence. The checksum described in the existing README is **mirror-manifest metadata, not independently confirmed agreement**. Until the source comparison is completed, no claim of independently authenticated NASA CBC data is warranted.

## 6. Hardware, user data, and deployment limitations

- **Hardware:** There is **no physical PoC or rHEALTH device interface** and no real laboratory quality-control signal. A `verified` flag on synthetic readings is a simulation field, not evidence of instrument accuracy.
- **User data:** The manual entry interface holds data in React memory and supports CSV download. Refreshing clears those entries; there is no authenticated patient profile, secure durable health record or deployed backend for this input workflow. Use only fictional/non-identifiable examples.
- **Offline:** Analysis executes in the browser but disconnected **first load** is not assured without a service worker/asset cache or separately served local build.
- **Medical and clinical:** No clinical study, human-subject trial, astronauts in flight, hospital reference-method study, sensitivity/specificity study or improved health-outcome study has been demonstrated.
- **AI:** The logic is deterministic rules; no trained predictive disease model, diagnosis, or autonomous medical decision exists.

## 7. Identified issues, limitations, and next actions

| Priority | Issue / next validation task | Closure evidence |
|---|---|---|
| **P0** | Confirm exact original NASA primary CBC file and reconcile mirror attribution | Source retrieval, checksums, row/column/units comparison, reproducible notebook or script |
| **P0** | Preserve a defensible distinction between historical NASA hackathon submission and post-submission development | Link to original Space Apps submission receipt/version and commit references |
| **P1** | Expand C1–C2 tests to independent reference fixtures, boundary, conflict and metadata validation | Version-controlled test matrix with observed outputs |
| **P1** | Build an independently labeled benchmark for C3; never call synthetic-fixture success clinical accuracy | Dataset specification, expected labels, false-alert results and limitations |
| **P1** | Complete C4–C6 participant and real-browser test protocol | Screenshots/logs, participant counts, task errors, timings and accessibility checks |
| **P2** | Address cross-mode status wording: in the synthetic `INSUFFICIENT DATA` path the message currently also mentions “User-entered values” | Separate simulation/manual error text and regression test |
| **P2** | Prototype an explicitly mocked device feed only after source, units, calibration metadata and errors are modeled | Fake-device contract and fault-injection tests; no device-compatibility claim |
| **P2** | Validate offline first-load and cached-data behavior | Browser network-disconnect experiment with versioned assets |

## 8. Release decision / reviewer sign-off

**Decision: ACCEPTABLE AS AN EDUCATIONAL RESEARCH DEMONSTRATION (limited scope).** The available evidence supports a functioning software prototype with the specific tested behaviors, not readiness for clinical or operational use.

- [x] Review existing source-level test descriptions
- [x] Confirm recorded Render production build outcome of **27 passed, 0 failed**
- [x] Preserve explicit synthetic/manual/NASA-attributed provenance distinctions
- [ ] Independent test rerun with recorded environment
- [ ] NASA source-file primary verification
- [ ] C3 false-alert benchmarking
- [ ] C4 user comprehension evaluation
- [ ] C5 controlled comparison
- [ ] C6 live browser/device acceptance

**Reviewer:** internal technical draft; no independent assessor has signed off.  
**Change control:** publish this report on `development-2.1` only until approved for production documentation. Do not imply that it was in the original NASA submission.

---

*Prepared from the repository code and the recorded Render build as of 29 November 2026. No clinical, NASA, astronaut-hardware, external certification, or global-award endorsement is claimed.*
