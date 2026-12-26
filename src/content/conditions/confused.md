---
title: Confused
txmn_id: 19
positive_or_negative: Negative
response_to_positive_condition: Replace
response_to_negative_condition: Replace
response_to_technique_use: '{target} gets muddled and does not use {name}!'
text_when_gained: NAME is confused.
effects:
- type: confused
  parameters:
  - '0.5'
sort: meta
contributors:
- Sanglorian
wiki_title: Confused
---

Instead of the technique chosen, the Confused monster uses a random technique 50% of the time. A technique that itself causes Confused is never chosen randomly.

## In the game's code

Applies the "confused" status to a monster.

This effect causes the monster to sometimes ignore its chosen technique
and instead use a random alternative. By default, there is a 50% chance
of confusion occurring, but the probability can be configured.

**Parameters**

- `chance`: The probability of the confused effect occurring (float between 0 and 1).
  Higher values increase the likelihood of confusion.

*From the [Tuxemon](https://github.com/Tuxemon/Tuxemon) source code, `tuxemon/core/effects/confused.py` (GPL-3.0).*
