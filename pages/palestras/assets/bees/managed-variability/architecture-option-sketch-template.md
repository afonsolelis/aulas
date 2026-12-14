# Architecture Option Sketch

BEES Functional Trainings · Engineering & Platform · Workshop 1 · Designing for Managed Variability

Group: ______   Lead: ______   Recorder: ______   Timekeeper: ______   Skeptic: ______

Fill one block per need. The sketch follows the chain business driver → quality scenario →
architectural decision → risk, so every line below should be traceable to the line above it.
Write ranges or "unknown" when you do not know. The working tables are in the other templates
of the kit (`utility-tree-template.md`, `rm-odp-table-template.md`, `atam-table-template.md`
and `decision-record-template.md`); this sketch is the one-page summary of them.

---

## Need __: ________________________________

### 1. Drivers (SP1 Business)

**Business driver served by this need:**

**Stakeholders and their concerns** (retailer, sales representative, distributor, market team,
platform team, product, fiscal):

**Type of variation** (domain / commercial / regulatory / release / infrastructure):

### 2. Quality scenarios (SP2 Quality requirements)

One scenario per need at least, with a response measure. Use ISO/IEC 25010:2023 names for the
characteristic.

| ID | Characteristic / sub-characteristic | Source | Stimulus | Artifact | Environment | Response | Response measure | Priority (business, technical) |
|---|---|---|---|---|---|---|---|---|
| QS-_ | | | | | | | | (H/M/L, H/M/L) |

### 3. RM-ODP placement (SP3 Architecture)

**Viewpoint where the variation originates** (Enterprise / Information / Computational /
Engineering / Technology) and why:

**Viewpoints where it has to be realised:**

### 4. Two approaches

| | Approach A | Approach B |
|---|---|---|
| Description and viewpoint in which it acts | | |
| Effect on each quality scenario (+ / − / neutral) | | |

### 5. Analysis (ATAM)

| Finding | Kind (sensitivity point / tradeoff point / risk / non-risk) | Approach | Scenarios affected |
|---|---|---|---|
| | | | |

**Risk themes** (risks that share a cause):

### 6. Decision and rationale

**Approach chosen:**

**Rationale, in terms of the scenarios:**

**Decided by** (names or roles of the people in the group; the decision is theirs, whatever the
agent suggested):

**AI assistance used** (what the agent proposed, what the group accepted, changed or rejected):

**Missing information:**

### 7. What would change our mind

The fact, measurement or event that would reverse the decision:

---

## Class 1 only: agent impact map for `compute_tax` (need 1)

| Occurrence reported by the agent | Confirmed? (yes/no) | Notes |
|---|---|---|
| | | |

Occurrences the agent missed:

Does the map confirm that the chosen approach is feasible in the code, and at what cost?
