# IMMUNOTRACK 2.0 — Autonomous Immune Health Monitoring & Decision Support

**NASA Space Apps Challenge 2026 — Health Monitoring Software**  
**Team:** Jahiz AI (Saudi Arabia)  
**Status:** Research demonstration — **not a medical device**

## High-Level Summary

IMMUNOTRACK 2.0 explores a locally computed approach to longitudinal immune-health monitoring for astronauts. A transparent JavaScript engine calculates the neutrophil-to-lymphocyte ratio (NLR), compares values with a personal historical baseline, explains unusual simulated trends, and withholds interpretation when data quality is inadequate. It is a research prototype rather than a diagnosis, infection prediction, or clinical recommendation system.

## 🎯 NASA Research Alignment

IMMUNOTRACK 2.0 is designed to address NASA's Human Research Roadmap Gap **IM-201** (Monitoring immune functions during spaceflight). Our research goal is to provide a locally running decision-support tool to help crews interpret immune data such as NLR, with a future pathway to onboard measurements. The mission-simulation engine uses synthetic measurements. A separate evidence panel also calculates NLR from four traceable Inspiration4 CBC rows attributed to NASA OSDR OSD-569 via a publicly accessible third-party mirror; a 29 November 2026 GitHub Actions audit fetched the official NASA-hosted transformed CSV and confirmed a byte-for-byte match with the public mirror. The prototype has not replaced or reduced reliance on Earth-based laboratories.

**Scope clarification:** This paragraph describes the *intended research alignment and future goal*. This prototype has not been clinically validated, flown in space, integrated with onboard diagnostic hardware, or demonstrated to replace Earth-based laboratories.

**Reference:** [NASA Human Research Roadmap — Gap IM-201](https://humanresearchroadmap.nasa.gov/Gaps/gap.aspx?i=669)

## Features

- Three interactive, **fully synthetic** astronaut cases: A (stable), B (gradual trend), C (missing / unverified samples).
- **Manual Input** mode: add date-stamped reference and follow-up neutrophil/lymphocyte counts; calculate NLR; view a provisional personal trend and session history; remove entries or export the local session to CSV. Both `cells/µL` and `10³ cells/µL` units are supported.
- **Three separate views**: Synthetic Simulation, Manual Input, and NASA Research. Manually entered readings are never represented as NASA measurements or laboratory-verified data.
- Separate NASA-origin OSD-569 CBC **research-evidence panel**: four source-identifiable C001 preflight/postflight counts from a public mirror, with reproducible NLR calculations (not used as synthetic astronaut baselines).
- NLR calculation from neutrophil and lymphocyte counts, with input validation and individual median baseline.
- Explainable, *experimental* trend rules. No AI model or clinical inference is claimed.
- Explicit data-quality refusal rather than forcing a risk label.
- Client-side processing: the analysis does not send data to a remote model or API.
- Automated unit tests using Node's native test runner.

## Validation evidence (draft)

The [Validation Report (draft, 29 November 2026)](VALIDATION_REPORT.md) documents **54/54 JavaScript tests and 8/8 Python verifier tests passing on the development branch**, plus a **verified byte match** between the NASA-hosted OSD-569 transformed CSV and the public mirror. Clinical evaluation, false-alert benchmarking, user research, and browser testing remain open. This is documentation of post-event development and **not part of the verified original Space Apps submission**.

## Competitive Advantage

IMMUNOTRACK 2.0 is an exploratory research prototype. Its **design differentiators**, rather than experimentally established superiority over other products, are:

- **Focused immune-monitoring concept:** Instead of attempting to diagnose many unrelated conditions, it explores the neutrophil-to-lymphocyte ratio (NLR) as a non-specific trend indicator using individual baseline measurements.
- **Transparent data provenance:** The mission scenarios are explicitly **synthetic**, manual entries are labeled **user-entered and not instrument-verified**, and a **separate research panel** shows traceable CBC observations attributed to NASA OSDR-569/Inspiration4 through a public third-party mirror. An independent 29 November 2026 audit confirmed a byte-for-byte match with a NASA-hosted original transformed CSV; these research measurements are not fed into the simulation baseline.
- **Explainable, rule-based interpretation:** The prototype calculates NLR, checks for a relative increase against the baseline and three consecutive rising valid-format monitoring readings, and displays why a *research-only review prompt* appeared. Reported sleep is optional contextual information in synthetic scenarios, **not evidence of causation or a prerequisite for the alert**.
- **Data-quality-aware behavior:** The software withholds a trend interpretation when measurements are missing, explicitly unusable, or insufficient. This helps demonstrate cautious software handling, but **cannot confirm that a plausible device measurement is accurate or guarantee crew safety**.
- **Individual reference approach:** The demo uses the median of at least three eligible baseline measurements for the same simulated or manually entered individual, rather than applying another person's baseline or a population-wide value. This approach has **not yet demonstrated clinical validity or improved health outcomes**.

**Evidence boundary:** These are implementation characteristics and research goals, not verified competitive rankings, validated disease predictions, medical certifications, or proof of superior clinical performance. Hardware integration, independent data validation, and Earth-based human testing remain future work.

## Data provenance

**Two deliberately separate data tracks**:

1. **Mission simulation (A/B/C):** Every reading and baseline in the three interactive astronaut scenarios is `Synthetic`. No synthetic point is labeled as a NASA measurement.
2. **NASA research-evidence panel:** Four source-identifiable CBC rows for the **same anonymized individual C001** are included from a *public third-party mirror* of the NASA OSDR **OSD-569 / LSDS-7 Complete Blood Count** transformed CSV. Neutrophils and lymphocytes use the source's absolute counts (cells/µL), and NLR is computed at runtime. The values are preflight and postflight, **not in-flight daily trends**.

| Source sample | Neutrophils (cells/µL) | Lymphocytes (cells/µL) |
| --- | ---: | ---: |
| `C001_whole-blood_L-92_cbc` | 2,349 | 2,241 |
| `C001_whole-blood_L-44_cbc` | 2,998 | 1,859 |
| `C001_whole-blood_L-3_cbc` | 3,570 | 2,667 |
| `C001_whole-blood_R+1_cbc` | 2,685 | 1,640 |

The preflight reference number shown in the research panel is the **median of these three C001 preflight NLR values**, not an externally validated medical cutoff. This reference is **not transferred to simulated astronauts A/B/C**. The previously suggested arbitrary number `2.27` was not validated and is not used.

**Source integrity verification (29 Nov 2026):** A [GitHub Actions validation run](https://github.com/majmaah99-ops/IMMUNOTRACK/actions/runs/46290777116) independently retrieved `LSDS-7_Complete_Blood_Count_CBC_TRANSFORMED.csv` from NASA's official OSDR-569 GEODE download endpoint and separately fetched the public third-party mirror. Both files were **9,317 bytes** and **byte-for-byte identical**, with SHA-256 `32e4f9c97d3b636b5d5c2e72dab8c4d3319dee64c437508b092dad04603b2b8f`. All four C001 sample identifiers, absolute neutrophil and lymphocyte counts, and NLR calculations were cross-checked. The official NASA request redirected to NASA's data storage service. This establishes **file-level source integrity for this public transformed file**, not laboratory instrument accuracy, human clinical validity, or proof of a spaceflight health effect. The selected C001 rows do not involve the separately reported C003 L-92 column anomaly.

- [NASA OSDR study OSD-569](https://osdr.nasa.gov/bio/repo/data/studies/OSD-569)
- [Public mirror source CSV](https://github.com/ibeastmanish/ASCLEPIUS/blob/main/data/raw/LSDS-7_Complete_Blood_Count_CBC_TRANSFORMED.csv)
- [Public mirror provenance manifest](https://github.com/ibeastmanish/ASCLEPIUS/blob/main/data/manifest.json)
- [NASA official transformed CBC file](https://osdr.nasa.gov/geode-py/ws/studies/OSD-569/download?source=datamanager&file=LSDS-7_Complete_Blood_Count_CBC_TRANSFORMED.csv)
- [Reproducible source-verification evidence](https://github.com/majmaah99-ops/IMMUNOTRACK/actions/runs/46290777116)
- [NASA OSDR repository](https://osdr.nasa.gov/)
- [NASA Human Research Roadmap](https://humanresearchroadmap.nasa.gov/)

**Eligibility note:** Inclusion of NASA-origin data does not alone establish eligibility for NASA Space Apps Global Awards. The team must confirm that its selected resource is among those listed for this specific challenge and cite all resources and third-party mirrors accurately in the submission.

## Manual Input — research-only prototype

Select **02 · Manual Input** in the application. Enter an absolute neutrophil count (ANC), absolute lymphocyte count (ALC), the **same** units for both, a date, and either **Baseline** or **Monitoring**. NLR = ANC / ALC is unitless. The form accepts both `10³ cells/µL` and `cells/µL` and normalizes internally.

- At least **three** valid-format baseline entries from **different dates** are required before evaluating the provisional trend of follow-up readings. Baseline dates must precede monitoring dates.
- The two input states are deliberately distinct: **Entered — format checked only** (usable for exploratory calculations, **not instrument-verified**) and **Unverified/missing** (excluded from NLR trend calculations). An entered value may still be inaccurate.
- The 18% rise and three-consecutive-readings criteria remain **illustrative demo logic** only. Any manual trend alert is marked **PROVISIONAL**; it is not a diagnostic assessment.
- The manual session is held **only in in-memory React state**; it is **cleared on page refresh or tab close**. No upload, server-side storage, authentication, or device integration occurs. Export CSV allows the user to keep a local copy; be mindful of who can access downloaded files.
- **Do not enter identifiable or sensitive real patient data** into this hackathon prototype. Use fictional or de-identified test values. No clinical or instrument validation has been performed.
- The NASA research panel is separate. Its observational C001 reference is **never applied** to manually entered or synthetic astronauts.

The `src/manualInput.js` module validates dates, measurement ordering, duplicate phase/date entries, units and numerical constraints, and provides CSV export. It has a dedicated automated test suite. The production `npm run build` also runs `npm test` first.

## How the experimental engine works

1. Read neutrophil and lymphocyte counts from each **verified** sample; invalid/missing/unverified samples are not interpreted.
2. Compute `NLR = neutrophils / lymphocytes`, provided lymphocytes are positive.
3. Compute personal median baseline from **at least 3 verified reference measurements**.
4. Trigger a **review prompt** only when the latest NLR is at least **18% above baseline AND three consecutive verified mission measurements are increasing**.
5. If more than 35% of mission measurements are missing/unverified, the current sample is invalid, or baseline is inadequate, return **INSUFFICIENT DATA**.
6. Report what the rule observed and suggest only verification / protocol-based follow-up, not a diagnosis.

**Important:** The 18%, 35%, three-sample and sleep-context settings are illustrative demo choices, **not NASA or clinical safety thresholds**. NLR is a non-specific marker that can vary for many reasons. A high NLR is not proof of infection or immune dysfunction. A green demo label means only that the example rule did not trigger, not that the astronaut is healthy.

## Run locally

Requires modern Node.js (recommended 20+).

```bash
git clone https://github.com/majmaah99-ops/IMMUNOTRACK.git
cd IMMUNOTRACK
npm install
npm run dev
```

Open the local address displayed by Vite (typically `http://localhost:5173`).

```bash
npm test
npm run build
npm run preview
```

### Offline scope

Analysis is implemented entirely in client-side JavaScript with no backend dependency. **Offline-first does not yet mean the app can always be loaded after the internet is disconnected**: that requires service-worker / asset-caching support, or a locally served production build. For a real demonstration, run Vite locally or serve the built `dist/` folder and then verify the absence of network requests. A production-grade offline-capable PWA remains future work.

## 🧪 Validation & Hardware Integration Plan

**Current status:** This is a browser-based research prototype; no physical blood analyzer, clinical workflow, NASA analog campaign, or spacecraft hardware is connected or tested. All A/B/C mission scenarios are synthetic. A separate research panel computes NLR from selected Inspiration4 CBC rows attributed to NASA OSDR-569 through a public third-party mirror byte-matched against the official NASA-hosted transformed source on 29 November 2026.

**Why hardware matters:** Software cannot make an unreliable measurement reliable. A proposed future interface would accept data from a qualified, calibrated point-of-care (PoC) blood analyzer after verifying its measurement method, units, sample and instrument identifiers, calibration/quality-control status, timestamps, transport integrity, and traceable provenance. **rHEALTH ONE is an illustrative technology reference, not a device integrated with, certified for, or endorsed as compatible with IMMUNOTRACK.** Published research describes an rHEALTH ONE cytometry demonstration on the ISS; this does not mean it outputs our required differential blood counts or offers an integration API.

**What our present data-quality checks do:** The demo rejects explicitly missing or unverified measurements, invalid numeric values, zero lymphocyte denominators, inadequate baseline data, and excessive gaps. These software checks **cannot independently detect a miscalibrated analyzer, pre-analytical blood-sample problems, systematic measurement bias, or whether a plausible-looking value is accurate**. A verified label in a synthetic case is a demo input flag, not physical validation.

### Proposed validation stages (not yet completed)

1. **Software and data verification (present prototype, additional verification required):** Unit-test the NLR formula and failure handling; independently obtain and checksum the primary NASA OSDR file; verify sample identities, units, and CBC arithmetic; build a reference test corpus. Record error-handling performance and software test results separately from any clinical performance claims.
2. **Bench and Earth-based human research (future, conditional on approvals):** Connect a suitable PoC analyzer, compare its readings against laboratory reference methods across expected operating conditions, and measure agreement, repeatability, missingness, and data-transfer failures. Only after ethics review, informed consent, hardware suitability assessment and partnership approval, propose human-factors studies in an appropriate terrestrial analog (for example NASA HERA or an Antarctic station). Analog habitats simulate isolation and operational constraints, **not the full physiological effects of microgravity or space radiation**.
3. **Spaceflight qualification and operational validation (long-term aspiration):** Subject the proposed hardware/software system to flight safety, reliability, cybersecurity, human factors and medical requirements. Seek a suitable in-orbit demonstration, potentially the ISS if a mission sponsor and program authorize it, before considering deep-space use. **No ISS test or flight approval is scheduled or claimed.**

**Proposed success measures:** CBC measurement agreement with a reference instrument (if hardware is added), data completeness and traceability, correctly handled invalid records, false-alert rate, sensitivity/specificity against an independently adjudicated reference **only when clinically defined**, time to interpret a case, usability, and resilience under simulated communication delays. Baseline comparisons should be within-person and not inferred from an unrelated astronaut's samples.

**Research context:**
- [NASA — Analog Missions](https://www.nasa.gov/analog-missions/)
- [NASA — HERA facility](https://www.nasa.gov/hera-about-hera/)
- [rHEALTH ONE cytometry aboard the ISS (peer-reviewed research)](https://pubmed.ncbi.nlm.nih.gov/38528030/)

## Limitations / safety

This is educational research software created for a hackathon. It is **not** a clinical diagnostic tool, medical device, immune-risk predictor, astronaut flight-certified system, or substitute for physician oversight and mission medical protocols. It cannot prove that sleep influences NLR, reduce infections, or independently manage a crew member's health. The NASA-origin research panel is descriptive only, without clinical inference. The three demonstration scenarios are illustrative and do not establish sensitivity, specificity, or real-world performance.

## Use of AI tools

AI assistance was used to draft and refine code, project documentation, and UI structure. Outputs require human review, testing, and verification by the team. No autonomous clinical decision-making or AI diagnostic model is claimed.

## Team — Jahiz AI

- Hathal hadi Alsahli
- Rema Hathal Alsahli
- Wateen Hathal Alsahli
- Sadem Lafi Almutairi

## License / credit

Project materials are authored for the team's hackathon submission. NASA is credited only as a source of public research context; **NASA does not endorse this prototype**.
