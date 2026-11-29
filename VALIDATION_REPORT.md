# IMMUNOTRACK 2.0 — Validation Report (Draft)

**Project:** IMMUNOTRACK 2.0 — Exploratory Immune Trend Monitoring and Decision Support  
**Team:** Jahiz AI  
**Report date:** 29 November 2026  
**Version:** Draft v0.2 — expanded validation and primary NASA source audit; not clinically validated  
**Scope:** Source-level software unit tests, research-data provenance, operational build evidence, and outstanding evaluation tasks  
**Development branch:** `development-2.1` (post-event work). This document is **not evidence of the NASA Space Apps submission package**.

> **Executive finding (updated 29 Nov 2026):** IMMUNOTRACK implements a deterministic NLR calculation and transparent experimental trend rules. A GitHub Actions run on `development-2.1` passed **53/53 JavaScript tests and 8/8 Python source-verifier tests** and built the app successfully. The NASA-hosted OSD-569 transformed CBC file was independently retrieved and found **byte-for-byte identical** to the public mirror (9,317 bytes; SHA-256 `32e4f9c97d3b636b5d5c2e72dab8c4d3319dee64c437508b092dad04603b2b8f`). These findings establish narrow **software correctness and public source integrity**, not diagnostic performance, instrument accuracy, human-subject benefit, NASA flight qualification, or Global Awards eligibility.

## 1. Scope and system under test

The application is a React/Vite browser prototype with three visibly separated views:

1. **Simulation:** synthetic astronaut scenarios A (no demo trend alert), B (experimental trend review), and C (insufficient or unverified readings).
2. **Manual Input:** date-stamped, user-entered ANC and ALC values; unit selection; provisional NLR trend; temporary in-memory history and CSV export. **Entered means format-checked, not device-verified**. Do not use real identifiable patient data.
3. **NASA Research:** a separate descriptive panel with four C001 Inspiration4 CBC observations from a mirror **independently byte-matched against the NASA-hosted OSD-569 transformed file on 29 Nov 2026**. These observations are **not** imported into simulation or manual baselines.

The core is an interpretable **JavaScript rules engine, not a trained machine-learning model**. No real device connection, medical diagnosis, treatment recommendation or autonomous clinical workflow is implemented.

**Primary code evidence**

- [`src/immuneEngine.js`](src/immuneEngine.js) — NLR, baseline, trend and insufficient-data rules
- [`src/scenarios.js`](src/scenarios.js) — three explicitly synthetic scenarios
- [`src/manualInput.js`](src/manualInput.js) — units, dates, source labels, export
- [`src/ManualPanel.jsx`](src/ManualPanel.jsx) — manual-input interface
- [`src/nasaEvidence.js`](src/nasaEvidence.js) — NASA-attributed descriptive observations and provenance
- [`README.md`](README.md) — study links, intended use, limitations and roadmap

## 2. Automated test execution — observed result

| Item | Recorded result |
|---|---|
| Source of execution evidence | Render production deployment logs, 29 Nov 2026 |
| Tested production commit | [`3279433eb1718d61b99a25617679d3e7ed6414ed`](https://github.com/majmaah99-ops/IMMUNOTRACK/commit/3279433eb1718d61b99a25617679d3e7ed6414ed) (`main`) |
| Render deploy ID | `dep-dc60cvq9lscs73ftmkvg` |
| Render build ID | `bld-dc60cvq9lscs73ftml00` |
| Framework | Node built-in test runner (`node --test src/*.test.js`), then Vite production build |
| Production test outcomes (`main`) | **27/27 passed, 0 failed** (historical production build; unchanged) |
| Development validation run | [GitHub Actions run 46290777116](https://github.com/majmaah99-ops/IMMUNOTRACK/actions/runs/46290777116), commit `c63ebbeab05b353e7bc11764e91ef8ffa439045f` (`development-2.1`) |
| Development JavaScript tests | **53/53 passed, 0 failed** |
| Development Python source-verifier tests | **8/8 passed** using synthetic offline fixtures |
| Development Vite production build | **Succeeded** in the same GitHub Actions run |
| NASA primary source audit | **Official NASA URL retrieval + byte-for-byte public mirror match verified** (artifact attached to same run) |
| Build outcome | Vite build successful; Render deployment status **live** at 2026-11-29 11:03:41 UTC |
| Execution notes | An automated GitHub Actions run performed the updated tests. **No independent human laboratory/clinical audit** or additional real-browser test is claimed. |

**Automated suite breakdown (development):** `src/immuneEngine.test.js` 14, `src/manualInput.test.js` 9, `src/nasaEvidence.test.js` 4, `src/immuneEngine.expanded.test.js` 10, `src/manualInput.expanded.test.js` 16 = **53 JavaScript unit tests**. Additionally, `scripts/test_verify_nasa_source.py` provides **8 Python tests** for CSV parsing, duplicate/missing values, byte equality and local-file provenance safeguards. These are *software test cases*, not clinical study participants.

**Reproduce from an available source checkout:**

```bash
npm install
npm test
npm run build
python3 -m unittest discover -s scripts -p 'test_*.py' -v
python3 scripts/verify_nasa_source.py --download-official --fetch-mirror --output validation_evidence/nasa-source-check.json
```

The `prebuild` package script also runs `npm test` automatically. Record the operating system, Node version, exact commit and command output when conducting the next independent run. The `development-2.1` report branch contains additional documentation; the cited passing run was for the specified **production** commit rather than a separate execution of the report branch.

## 3. C1–C6 validation matrix

| ID | Objective | Existing verifiable evidence | Current status | Evidence required to close |
|---|---|---|---|---|
| **C1** | Arithmetic and unit correctness | **Expanded passing tests:** four sample ratios rechecked; median for odd/even and outlier sets; unit normalization; float tolerance; nonfinite division overflow; zero reference suppresses percent alert. NASA-hosted file byte-matched against mirror. | **Software tests passed; external medical verification still open** | Expanded independent datasets/reference instruments; numerical coverage audit and measurement uncertainty model |
| **C2** | Quality and bad-input handling | **Expanded passing tests:** invalid/leap dates, duplicates and chronology, unsupported phase/quality/unit, blanks, nonfinite values and normalization overflow, sorting, missing/unverified latest sample and 35% missingness boundary. | **Software tests passed; device/error-injection validation still open** | Device-level calibration data, cross-source conflicts, UI acceptance and larger fault corpus |
| **C3** | False-alert behavior | Tests confirm the designed rule activates for synthetic B and does not activate for synthetic A, or when trend data are insufficient in C. | **NOT statistically evaluated** | Prespecified independent labeled corpus, confusion matrix, false-alert rates with uncertainty; **do not report clinical sensitivity/specificity from synthetic fixtures** |
| **C4** | Explanation comprehension | The interface exposes status, rule explanations, and suggested next actions. | **NOT usability tested** | User protocol, participant sample, comprehension questions, observed misunderstandings and results |
| **C5** | Decision-support benefit | A client-side workflow exists, but no controlled before/after or comparative task study is recorded. | **NOT measured** | Predefined comparable tasks, baseline condition, time/error data and reproducible analysis |
| **C6** | Browser/mobile acceptance | Render production build succeeds. UI has responsive styles and manual-input controls. | **NOT comprehensively tested in a browser** | Documented desktop/mobile browser matrix, screenshots/video, record insertion/deletion, CSV download, section switching, keyboard accessibility and offline scenario |

**Evidence boundary:** Passing source-level tests supports only their explicit software behaviors. File-level source integrity confirms the transformed source bytes, **not the medical accuracy of the original measurement**. Neither establishes clinical, hardware, security, human-use, or browser acceptance.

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

The code calculates NLR from these counts and a **preflight-only within-C001 median** for descriptive comparison. The 29 Nov 2026 CI audit fetched the **NASA-hosted original transformed CSV** and verified the third-party mirror is **byte-for-byte identical**. This is **not** a longitudinal in-flight time series, external clinical reference range, or demonstration of spaceflight causation.

- Original study: https://osdr.nasa.gov/bio/repo/data/studies/OSD-569
- Public mirror: https://github.com/ibeastmanish/ASCLEPIUS/blob/main/data/raw/LSDS-7_Complete_Blood_Count_CBC_TRANSFORMED.csv
- Mirror manifest: https://github.com/ibeastmanish/ASCLEPIUS/blob/main/data/manifest.json

**Source-integrity audit COMPLETED (29 Nov 2026):** The [GitHub Actions run 46290777116](https://github.com/majmaah99-ops/IMMUNOTRACK/actions/runs/46290777116) fetched `LSDS-7_Complete_Blood_Count_CBC_TRANSFORMED.csv` using NASA's official OSDR-569 download URL (which redirected to its S3-backed repository), independently downloaded the public mirror and confirmed **byte-for-byte equality**. Both files were **9,317 bytes** with SHA-256 `32e4f9c97d3b636b5d5c2e72dab8c4d3319dee64c437508b092dad04603b2b8f`; the four C001 rows and count fields were validated. The run includes an auditable JSON artifact, and `scripts/verify_nasa_source.py` reproduces this check. This resolves the **file-identity comparison**, but **does not** validate original laboratory instrument accuracy, establish a medical cutoff, or prove a flight-related health effect.

## 6. Hardware, user data, and deployment limitations

- **Hardware:** There is **no physical PoC or rHEALTH device interface** and no real laboratory quality-control signal. A `verified` flag on synthetic readings is a simulation field, not evidence of instrument accuracy.
- **User data:** The manual entry interface holds data in React memory and supports CSV download. Refreshing clears those entries; there is no authenticated patient profile, secure durable health record or deployed backend for this input workflow. Use only fictional/non-identifiable examples.
- **Offline:** Analysis executes in the browser but disconnected **first load** is not assured without a service worker/asset cache or separately served local build.
- **Medical and clinical:** No clinical study, human-subject trial, astronauts in flight, hospital reference-method study, sensitivity/specificity study or improved health-outcome study has been demonstrated.
- **AI:** The logic is deterministic rules; no trained predictive disease model, diagnosis, or autonomous medical decision exists.

## 7. Identified issues, limitations, and next actions

| Priority | Issue / next validation task | Closure evidence |
|---|---|---|
| **P0 — COMPLETED (29 Nov)** | NASA-hosted transformed CBC file matched against separate mirror | [Actions run 46290777116](https://github.com/majmaah99-ops/IMMUNOTRACK/actions/runs/46290777116), 9,317 bytes, matching SHA-256, C001 row validation, reusable `scripts/verify_nasa_source.py` |
| **P0** | Preserve a defensible distinction between historical NASA hackathon submission and post-submission development | Link to original Space Apps submission receipt/version and commit references |
| **P1 — PARTIALLY COMPLETED (29 Nov)** | Expand C1–C2 software tests | **53 JavaScript and 8 Python tests passed**; remaining: device-level metadata, larger fault-injection corpus and independent calibration/reference validation |
| **P1** | Build an independently labeled benchmark for C3; never call synthetic-fixture success clinical accuracy | Dataset specification, expected labels, false-alert results and limitations |
| **P1** | Complete C4–C6 participant and real-browser test protocol | Screenshots/logs, participant counts, task errors, timings and accessibility checks |
| **P2** | Address cross-mode status wording: in the synthetic `INSUFFICIENT DATA` path the message currently also mentions “User-entered values” | Separate simulation/manual error text and regression test |
| **P2** | Prototype an explicitly mocked device feed only after source, units, calibration metadata and errors are modeled | Fake-device contract and fault-injection tests; no device-compatibility claim |
| **P2** | Validate offline first-load and cached-data behavior | Browser network-disconnect experiment with versioned assets |

## 8. Release decision / reviewer sign-off

**Decision: ACCEPTABLE AS AN EDUCATIONAL RESEARCH DEMONSTRATION (limited scope).** The available evidence supports a functioning software prototype with the specific tested behaviors, not readiness for clinical or operational use.

- [x] Review existing source-level test descriptions
- [x] Confirm recorded Render production build outcome of **27 passed, 0 failed**
- [x] Confirm development validation: **53 JS + 8 Python tests passed**
- [x] Verify independent NASA-hosted transformed CSV download matches public mirror bytes
- [x] Preserve explicit synthetic/manual/NASA-attributed provenance distinctions
- [ ] Independent test rerun with recorded environment
- [x] NASA source-file primary **byte-match verification** — [Actions evidence](https://github.com/majmaah99-ops/IMMUNOTRACK/actions/runs/46290777116)
- [ ] C3 false-alert benchmarking
- [ ] C4 user comprehension evaluation
- [ ] C5 controlled comparison
- [ ] C6 live browser/device acceptance

**Reviewer:** internal technical draft; no independent assessor has signed off.  
**Change control:** publish this report on `development-2.1` only until approved for production documentation. Do not imply that it was in the original NASA submission.

---

*Prepared from the repository code and the recorded Render build as of 29 November 2026. No clinical, NASA, astronaut-hardware, external certification, or global-award endorsement is claimed.*
