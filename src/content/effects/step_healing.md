---
title: Step Healing
for_techniques: true
---

`step_healing x, y, z` Heal based on the number of Steps that the user has taken. *(No such examples yet.)*

## In the game's code

Applies the "step_healing" effect to a technique.

This effect restores HP to one or more target monsters based on the
number of steps taken by the user's party. The healing scales
logarithmically, providing diminishing returns as the step count
increases. This mechanic ties exploration and movement directly into
combat recovery.

**Parameters**

- `objectives`: Colon-separated string specifying which monsters are
  healed. Examples:
    - `enemy_monster` → heals only the enemy.
    - `own_monster` → heals only the user.
    - `enemy_monster:own_monster` → heals both the enemy and the user.
- `healing_factor`: Float multiplier applied to the logarithmic healing
  formula.
- `scaling_constant`: Float divisor used in the healing formula to
  normalize step counts.

*From the [Tuxemon](https://github.com/Tuxemon/Tuxemon) source code, `tuxemon/core/effects/step_healing.py` (GPL-3.0).*
