---
title: Breeding
section: monsters
subsection: other
contributors:
- Jaskrendix
wiki_title: Breeding
---

## Breeding at the Daycare

Monsters breed when they are left at the <a href="Paper_Town#Daycare_Center" class="wikilink" title="Paper Town#Daycare Center">Daycare Center in Paper Town</a>. A Daycare holds up to two monsters.

- For breeding, one must be male and the other female, and neither can be at the <a href="Basic" class="wikilink" title="Basic">Basic</a> stage. Standalone monsters (those without evolutions) can breed.
- The offspring is ready after 10,000 steps. There is an alert for the player at 5,000 steps and when the offspring is ready. .
- A single monster, or a non-breeding pair, gain experience instead: 1 XP for every 4 steps. With every step, the player is charged \$1 per XP point gained, and the monsters stop gaining XP if the player runs out of money.

## Spawning Process Summary

The Daycare creates one new offspring from its two parents. This process involves determining the genetic "seed" parent, inheriting tastes with a chance of mutation, and generating a unique name for the new monster.

---

### Determining the Genetic Seed Parent (`_determine_seed`)

The `_determine_seed` function decides which of the two parent monsters (mother or father) will contribute its species (slug) as the basis for the offspring. The offspring is the Basic form of that species. The selection follows a hierarchical set of rules, prioritizing biological fitness:

- **Evolution Stage:** The monster at a higher **evolutionary stage** is preferred. The stages are prioritized as `stage2` \> `stage1` \> `standalone`.
- **Total Stats:** If evolution stages are the same, the monster with **higher total base stats** (sum of all `StatType` values) is chosen.
- **Vitality Ratio (HP Ratio):** If total stats are also equal, the monster with a **greater vitality ratio** (current HP divided by max HP) is selected.
- **Type Effectiveness:** If all the above are equal, the function considers **type effectiveness**. The parent whose types are more effective against the other parent's types is chosen.
- **Type Resistance:** If that is tied as well, the parent that better resists the other's primary type is chosen.
- **Random Selection:** If all previous criteria are tied, the seed parent is chosen **randomly** between the mother and the father.

---

### Determining the Offspring's Name (`_determine_name`)

The `_determine_name` function generates a new name for the offspring by combining parts of the parents' names, starting with the seed parent's. The process aims to create a blended name while avoiding awkward combinations:

- **Vowel-Based Combination (Preferred):**
  - If both parent names contain at least one vowel (a, e, i, o, u, y), the function finds the vowel closest to the midpoint of each name.
  - The new name is formed by taking the first part of the first parent's name up to and including its closest midpoint vowel, and combining it with the second part of the second parent's name starting from its closest midpoint vowel.
- **Midpoint Split (Fallback):**
  - If either parent's name lacks a vowel, the function defaults to splitting each name at its **midpoint**.
  - The first half of the first parent's name is combined with the second half of the second parent's name.
- **Duplicate Character Removal:** After combining the name parts, any **consecutive duplicate characters** are removed (e.g., "Aarron" becomes "Aaron").
- **Capitalization:** The final generated name is **capitalized**.

---

### Level, Stats and Tastes

- **Level:** The average of the parents' levels, rounded down.
- **IVs:** For each stat, the higher of the two parents' <a href="Stats#IVs" class="wikilink" title="Stats#IVs">IVs</a>.
- **Tastes:** The warm and cold taste are each taken from a random parent. Each then has up to a 30% chance to change to a different taste; rarer tastes change less often.
- **Bond and experience:** Bred monsters start with a <a href="Bonding" class="wikilink" title="Bonding">bond</a> of 40 and gain <a href="Experience" class="wikilink" title="Experience">experience</a> 1.2 times as fast.

---

### Move Selection

The offspring inherits one move from the parent that is not the seed parent:

- A **random move** is selected from that parent's current moves.
- This move is **added** to the moves the offspring would normally know at its level.

## Ideas Spawning Process

### Enhancing Genetic Inheritance

#### Recessive/Dominant Traits & Genetic Mutations:

- Expand the taste mutation idea to other traits. Certain visual traits (patterns, colors, markings) or even minor stat boosts/reductions could be governed by a recessive/dominant genetic system. This creates a "gene pool" for each species.
- Rare "mutations" could occur, leading to unique color variations (shinies), slightly altered stat distributions, or even entirely new (but minor) cosmetic features. Make these truly rare and exciting to obtain.

---

### Expanding Move Inheritance

#### Egg Moves:

- Instead of just one random move from the non-seed parent, introduce "Egg Moves." These are specific moves that a monster can only learn if bred from parents who know those moves, even if the child species normally wouldn't learn them naturally. This encourages specific breeding combinations. (working on it)

#### Move Pool Combining:

- Perhaps the child has a chance to inherit moves from both parents' current move pools, not just one.
- Or, if a parent knows a move that the child could learn by leveling up later, the child might start with it earlier.

---

### Adding Depth to the Breeding Process

#### Compatibility/Affinity System:

- Introduce a "compatibility" or "affinity" stat between breeding partners. Higher compatibility (e.g., achieved by battling together, giving gifts, or having shared "tastes") could increase the chances of better offspring (e.g., higher IVs, more favorable taste inheritance, higher shiny chance).
- Certain monster types or "egg groups" could have natural higher compatibility.

#### Breeding Environment/Items:

- **Breeding Grounds:** Create specific "daycare" or "breeding centers" that offer different benefits. Some might accelerate egg hatching, others might increase the chance of good IVs, or influence specific traits.
- **Held Items:** Introduce items that parents can hold to influence the offspring:
  - Everstone equivalent: Guarantees the offspring inherits the parent's Nature.
  - Destiny Knot equivalent: Guarantees a certain number of IVs from the parents are passed down.
  - Items to influence gender, ability, or even specific stats.

#### Parental Sacrifices/Investment:

- Currently, parents are not "consumed." Consider a system where, to breed, parents might temporarily lose a small amount of "happiness" or require recovery time. This adds a strategic element to choosing which monsters to breed.
- Or, to achieve exceptionally strong offspring, parents might need to consume rare items, or have very high affection levels.

#### Pedigree/Lineage System:

- Track the "lineage" of a monster, showing its parents, grandparents, etc.
- Monsters from a long, strong lineage could have a slight innate bonus (e.g., increased EXP gain, slightly higher base stats). This encourages players to continue breeding from their best stock.
