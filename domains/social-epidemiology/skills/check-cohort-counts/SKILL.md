---
name: check-cohort-counts
description: Check participant counts in a study flow diagram or cohort description when exclusions, follow-up losses or reported sample sizes may disagree.
---

Use only the supplied counts. Keep people, records and visits separate.

1. Identify the starting population and the order of exclusions. Subtract only counts known to be sequential or mutually exclusive.
2. For two possibly overlapping exclusions A and B from the same N, remaining = N - A - B + overlap. The minimum uses the smallest feasible overlap, max(0, A + B - N). The maximum uses min(A, B). Show both endpoints in ascending order. Ask for the overlap if it changes the result.
3. Compare reported minus calculated. A positive difference means the report is too high. A negative difference means it is too low.
4. Write the label last. Use consistent only for a single exact match, inconsistent for any nonzero difference from a known count or a report outside the feasible range, and unresolved when a match depends on missing information.
