---
title: Exhausted
txmn_id: 11
positive_or_negative: Negative
response_to_positive_condition: Block
response_to_negative_condition: Replace
response_to_technique_use: Remove
text_when_gained: NAME is exhausted.
melee_multiplier: 0.5
ranged_multiplier: 0.5
effects:
- type: statchange
- type: exhausted
stat_modifiers:
  melee:
    value: 0.5
    operation: '*'
  ranged:
    value: 0.5
    operation: '*'
sort: meta
contributors:
- Sanglorian
wiki_title: Exhausted
---

Melee and Ranged halved.

## In the game's code

Applies the "exhausted" status to a monster.

This effect represents a state of fatigue where the monster clears its
current statuses and may trigger a follow-up condition when attempting
to perform a technique.

*From the [Tuxemon](https://github.com/Tuxemon/Tuxemon) source code, `tuxemon/core/effects/exhausted.py` (GPL-3.0).*
