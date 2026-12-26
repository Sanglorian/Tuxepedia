---
title: Recover
txmn_id: 15
positive_or_negative: Positive
response_to_positive_condition: Replace
response_to_negative_condition: Replace
text_when_gained: NAME is regenerating.
end_of_round_text: NAME recovers its lifeforce.
effects:
- type: recover
  parameters:
  - '16'
sort: meta
contributors:
- Sanglorian
wiki_title: Recovering
---

At the end of the round, heal 1/16 maximum HP. The condition ends when the monster is at full HP.

## In the game's code

Applies the "recover" status effect.

This effect restores HP to the host monster based on a divisor of its
maximum HP. Recovery may clear the status once the monster is fully
healed.

**Parameters**

- `divisor`: Integer value used to calculate the recovery amount.
    - Healing is determined by dividing the host's maximum HP by this
      divisor.

*From the [Tuxemon](https://github.com/Tuxemon/Tuxemon) source code, `tuxemon/core/effects/recover.py` (GPL-3.0).*
