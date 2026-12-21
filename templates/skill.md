# Creating a tstack skill

Follow the [Agent Skills specification](https://agentskills.io/specification). Copy the block below into a new folder as SKILL.md. Replace the example name in both places. Use lowercase words separated by single hyphens.

Use skills/ for a shared method or domains/<field>/skills/ for a specialized one. See the [cohort example](../domains/social-epidemiology/skills/check-cohort-counts/SKILL.md).

```markdown
---
name: example-method
description: Describe what this method does and when someone should use it.
---

State the necessary inputs and what to do if information is missing.

1. Describe the method.
2. Explain how to check the result.
3. Specify what to return and what uncertainty to flag.
```

Only the name and description are required header fields. The body prompts above are tstack suggestions. Add references/, assets/ or scripts/ only when needed.

For the current local queue, supply the reviewed instructions with the task. Workers receive text and cannot open this folder. Selecting a skill grants no access to files or tools.
