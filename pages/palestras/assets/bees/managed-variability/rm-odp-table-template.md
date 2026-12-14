# RM-ODP placement table template

BEES Functional Trainings · Engineering & Platform · Workshop 1 · Designing for Managed Variability

RM-ODP (ISO/IEC 10746) describes a distributed system from five viewpoints. A variation
originates in one of them and has to be realised in the others. The table places each need in
the viewpoint where it originates, which indicates who owns the rule and how long it lasts.

## Reference: the five viewpoints and variability

| Viewpoint | What it describes | Where variability appears |
|---|---|---|
| Enterprise | Purpose, scope, roles and policies of the business | Entitlement, commercial policy, service model, regulatory obligation |
| Information | The information handled and its meaning | Metadata, configuration schema per tenant or market |
| Computational | Functional decomposition into objects that interact at interfaces | Extension points, adapters, policy service |
| Engineering | Mechanisms that support distribution | Pool, silo or bridge; deployment stamps |
| Technology | The products and technologies chosen | Feature flag platform, infrastructure |

A frequent mistake is to solve a variation in a viewpoint other than the one in which it
originates. The usual case is a feature flag, which is a Technology mechanism with a temporary
life, used to implement an entitlement, which is an Enterprise policy that lasts as long as the
contract.

## Placement per need

| Need | Viewpoint of origin | Why | Owner of the rule | Expected life of the variation |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

## Two approaches per need

For each approach, state what changes in each viewpoint. An empty cell means the approach does
not touch that viewpoint.

### Need __

| Viewpoint | Approach A | Approach B |
|---|---|---|
| Enterprise | | |
| Information | | |
| Computational | | |
| Engineering | | |
| Technology | | |

Check before leaving this table: is either approach using a mechanism from a lower viewpoint to
carry a rule that belongs to a higher one?
