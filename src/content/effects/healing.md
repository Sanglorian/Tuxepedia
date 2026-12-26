---
title: Healing
for_techniques: true
---

`healing` Heal the target an amount equal to (7 + (the target's level \* the technique's "healing power" value)). For example, <a href="Gourmet" class="wikilink" title="Gourmet">Gourmet</a> has healing power 3.

## In the game's code

Applies the "healing" effect to a technique.

This effect restores HP to the user or its targets based on the
technique's healing power. The healing amount is calculated using
the same formula as the damage that would be dealt by a reliable
technique of equal power.

**Parameters**

- `objective`: Which targets to heal. When omitted, the technique's
  own target block is used (the same targets the other effects hit).
  Otherwise it may be any single target type, letting the heal target
  differently from the rest of the technique:

    - `own_monster`: the monster using the technique
    - `own_team`: the user's active team
    - `own_trainer`: the user's whole party
    - `enemy_monster`: the targeted monster
    - `enemy_team`: the target's active team
    - `enemy_trainer`: the target's whole party

*From the [Tuxemon](https://github.com/Tuxemon/Tuxemon) source code, `tuxemon/core/effects/healing.py` (GPL-3.0).*
