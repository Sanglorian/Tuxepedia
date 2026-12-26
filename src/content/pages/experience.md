---
title: Experience
section: monsters
subsection: other
contributors:
- Jaskrendix
- Sanglorian
wiki_title: Experience
---

# Monster Experience and Levelling System

Monsters range in level from 1 to 100. The number of experience points (XP) a monster has determines its level. Monsters primarily gain XP through battling other monsters, though other methods may exist.

## Current Implementation of Experience Points and Levelling

- When an enemy monster is eliminated, all player monsters that dealt any damage to it and have not fainted receive an equal portion of:

` * `**`(Total XP / Enemy Level) × Experience Required Modifier`**` — equivalent to `**`Enemy Level² × Experience Required Modifier`**

- A monster levels up when its total XP meets or exceeds:

` * `**`Experience Required Modifier × (Next Level)³`**

- The **Experience Required Modifier** affects both levelling and XP rewards:
  - For levelling up, it is applied to the monster gaining experience. This value is currently hard-coded to **1** for all player monsters.
  - For XP rewards, it is applied to the **defeated** monster — not the one gaining XP.
  - Opponent monsters (NPCs and wild encounters) can have custom Experience Required Modifiers defined in their respective JSON files.
  - The XP awarded to participating player monsters is calculated as:
    - **Defeated Monster's Level² × Defeated Monster's Experience Required Modifier**
- Monsters may increase multiple levels at once if enough XP is gained.
- Monsters do **not** gain XP once they reach the maximum level (100).
- Levelling up occurs **immediately**; morphing occurs **after the battle**.

## Experience Multipliers

XP gained is adjusted based on the monster's origin:

| Origin    | Multiplier |
|-----------|------------|
| Captured  | ×1.0       |
| Traded    | ×1.5       |
| Bred      | ×1.2       |
| Gifted    | ×1.2       |
| Purchased | ×0.9       |
| Rescued   | ×1.3       |
| Created   | ×1.0       |

## Sharing Experience Points

There are items that affect how XP is distributed:

- **<a href="XP_Transmitter" class="wikilink" title="XP Transmitter">XP Transmitter</a>**: If held by any monster in the party that has not fainted, half of the XP goes to participating monsters, and half to non-participating monsters. If every monster participated, XP is not halved before distributing. If one monster holds an XP Transmitter and another an XP Feeder, only the Transmitter works.
- **<a href="XP_Feeder" class="wikilink" title="XP Feeder">XP Feeder</a>**: Given to a specific monster to hold. Half of the XP goes to that monster, whether or not it participated, and half to (other) participating monsters. If no other monster participated, the holder gets all of the XP.

## Experience Items

Out-of-combat consumables that grant additional XP:

- **<a href="Tea" class="wikilink" title="Tea">Tea</a>**
- **<a href="Mystery_Tea" class="wikilink" title="Mystery Tea">Mystery Tea</a>**
- **<a href="Ancient_Tea" class="wikilink" title="Ancient Tea">Ancient Tea</a>**
- **<a href="Imperial_Tea" class="wikilink" title="Imperial Tea">Imperial Tea</a>**

Approximate XP effects:

- **Tea**: Advances a level 4 monster to level 8.
- **Mystery Tea**: Advances a level 9 monster to level 13.
- **Ancient Tea**: Advances a level 16 monster to halfway through level 20.
- **Imperial Tea**: Advances a level 25 monster to halfway through level 29.
