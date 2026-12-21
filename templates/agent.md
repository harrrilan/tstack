# Defining a tstack role

Use one Markdown file per reusable responsibility in agents/ or in a domain's agents/ folder. Describe who is responsible here. Put detailed methods in skills. The runner chooses the model, permissions and limits separately.

Adapted from the structure of [Anthropic's Grader Agent](https://github.com/anthropics/skills/blob/main/skills/skill-creator/agents/grader.md). This is a tstack convention. See the [evidence reviewer](../agents/evidence-reviewer.md).

```markdown
# Role name

## Role
Which decision or deliverable do you own? What is outside your scope?

## Inputs
Which approved evidence, criteria and candidate outputs are needed?

## Process
How do you reach the decision? What should you verify independently?

## Decision rules
What counts as success, a defect or insufficient evidence?

## Output
What must the next person receive to verify the decision?
```
