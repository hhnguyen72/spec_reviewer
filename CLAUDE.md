# Spec Reviewer — Claude Code instructions

Spec Reviewer v1: PM, Tester and Security agents review a spec and return
findings (verbatim cited line, why, handbook ID). A human decides every
finding. The AI never writes spec text. Build ONLY v1.

## Always loaded (keep these short)
@docs/rules/scope.md
@docs/rules/constraints.md
@docs/rules/workflow.md
@docs/rules/git.md

## Read on demand (do NOT import; open only when the task needs them)
- Scope and success criteria: docs/01-project.md
- Goals, requirements, stories: docs/02-spec.md
- Assumptions and risks: docs/02-risks.md
- Product layer (PM 101: problem, personas, RICE, metrics): docs/04-product.md
- Scoring rules: docs/eval/match-rule.md, docs/eval/gates.md, docs/eval/severity.md
- Practice cards: docs/handbook/README.md, then the card you need
- Long-term vision (direction only, never build toward it): docs/00-vision.md

## Commands
- Run tests: `python -m pytest -q`
