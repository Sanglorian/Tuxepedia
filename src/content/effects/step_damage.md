---
title: Step Damage
for_techniques: true
---

`step_damage x, y, z` Do damage based on the number of Steps that the user has taken. *(No such examples yet.)*

## In the game's code

Applies the "step_damage" effect to a technique.

This effect calculates damage to the target based on the number of steps
taken by the user monster. The damage scales logarithmically, allowing
diminishing returns as the step count increases. This mechanic ties
exploration or movement directly into combat effectiveness.

**Parameters**

- `objectives`: Colon-separated string specifying which monsters are
  affected. Examples:
    - `enemy_monster` → damages only the enemy.
    - `own_monster` → damages only the user.
    - `enemy_monster:own_monster` → damages both the enemy and the user.
- `scaling_factor`: Float multiplier applied to the logarithmic damage
  formula.
- `scaling_constant`: Float divisor used in the logarithmic formula to
  normalize step counts.

*From the [Tuxemon](https://github.com/Tuxemon/Tuxemon) source code, `tuxemon/core/effects/step_damage.py` (GPL-3.0).*
