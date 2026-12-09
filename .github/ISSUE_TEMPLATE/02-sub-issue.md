---
name: Atomic Task / Sub-Issue
about: One shippable piece of work, linked to a parent tracking issue
title: "[TASK] "
labels: ["enhancement"]
---

## Parent Context
Part of #<!-- parent issue number -->

## Deliverable
<!-- The exact change, small enough for one pull request -->

## Acceptance Criteria
- [ ] Ships with a test that needs no model, no GPU and no network
- [ ] Any figure it quotes has an assertion that recomputes it from a committed record
- [ ] If it runs a live match or a replay: the predictions are committed and pushed before any model call
- [ ] Safe to merge on its own
