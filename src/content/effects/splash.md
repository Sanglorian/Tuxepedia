---
title: Splash
for_techniques: true
---

`splash x` If the attack misses, do damage divided by x (usually 8, but 2 for <a href="Midnight_Mantle" class="wikilink" title="Midnight Mantle">Midnight Mantle</a>). <a href="Surf" class="wikilink" title="Surf">Surf</a> is such an example.

## In the game's code

Applies the "splash" effect to a technique.

This effect distributes damage across multiple targets. If the technique
misses, the damage is reduced by dividing it with the specified divisor.
Otherwise, full damage is applied to all valid targets.

**Parameters**

- `divisor`: Integer value used to reduce damage when the technique
  misses. Damage is divided by this value.

*From the [Tuxemon](https://github.com/Tuxemon/Tuxemon) source code, `tuxemon/core/effects/splash.py` (GPL-3.0).*
