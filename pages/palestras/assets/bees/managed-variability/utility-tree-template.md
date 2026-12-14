# Utility tree template

BEES Functional Trainings · Engineering & Platform · Workshop 1 · Designing for Managed Variability

The utility tree refines "the system is good" into quality characteristics, then into
sub-characteristics, then into concrete scenarios that can be measured. Each leaf receives two
ratings: importance to the business and technical difficulty (H, M or L). Scenarios rated (H, H)
are analysed first.

Use the names of ISO/IEC 25010:2023 for characteristics and sub-characteristics.

## Scenario format

Each scenario has six parts:

- **Source**: who or what generates the stimulus.
- **Stimulus**: the event that reaches the system.
- **Artifact**: the part of the system that is stimulated.
- **Environment**: the conditions under which it happens.
- **Response**: what the system does.
- **Response measure**: how the response is measured, with a number and a unit.

Example: "The fiscal team of a new country (source) requests its own tax rule (stimulus) in
order issuing (artifact) during normal operation of the other markets (environment); the rule
goes live with no change to core code (response) in 10 days or less and with no regression in
other markets (response measure)."

## Utility tree

| Characteristic | Sub-characteristic | ID | Scenario (one sentence with the six parts) | Business importance | Technical difficulty |
|---|---|---|---|---|---|
| Flexibility | Adaptability | QS-1 | | | |
| Flexibility | Scalability | QS-2 | | | |
| Maintainability | Modularity | QS-3 | | | |
| Maintainability | Modifiability | QS-4 | | | |
| Maintainability | Testability | QS-5 | | | |
| Reliability | Fault tolerance | QS-6 | | | |
| Performance efficiency | Time behaviour | QS-7 | | | |
| Security | Confidentiality / Integrity | QS-8 | | | |

Remove the lines the group does not need and add others. A tree with five well-measured
scenarios is more useful than one with fifteen vague ones.

## Scenario detail (copy one block per scenario)

**ID:** QS-_   **Need:** __   **Business driver it serves:**

| Part | Content |
|---|---|
| Source | |
| Stimulus | |
| Artifact | |
| Environment | |
| Response | |
| Response measure | |

## Prioritisation (mini-QAW)

1. Each participant proposes scenarios in turn until the ideas run out.
2. The group merges the scenarios that describe the same concern.
3. Each scenario receives the two ratings, by discussion or by dot voting.
4. The scenarios rated (H, H) go to the ATAM table.

Scenarios taken to the analysis: ______
