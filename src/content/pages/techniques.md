---
title: Techniques
section: techniques
subsection: mechanics
contributors:
- Sanglorian
wiki_title: Techniques
---

*This page describes the game mechanics of techniques. <a href=":Category:Technique" class="wikilink" title=":Category:Technique">:Category:Technique</a> is the list of techniques that have been designed and <a href="Creating_Techniques" class="wikilink" title="Creating Techniques">Creating Techniques</a> is the guide to making your own techniques.*

Techniques are discrete attacks, blocks, tricks and other manoeuvres that tuxemon perform in combat.

Each tuxemon knows between one and four techniques at any one time, but which techniques they know can change. A monster can also re-learn techniques from earlier levels, by visiting the <a href="Dojo_of_the_Elements" class="wikilink" title="Dojo of the Elements">Dojo of the Elements</a>.

### Acquisition

Each tuxemon learns techniques at certain levels according to their species (so all <a href="Rockitten" class="wikilink" title="Rockitten">Rockitten</a> have the opportunity to learn <a href="Ram" class="wikilink" title="Ram">Ram</a> at level 1 and <a href="Mudslide" class="wikilink" title="Mudslide">Mudslide</a> at level 4, for example.)

A tuxemon can also learn techniques through other ways, most notably by having a technique teaching <a href="Item" class="wikilink" title="Item">Item</a> used on them.

### Accuracy and Potency

Accuracy (0 to 100%): Accuracy is the chance of the technique succeeding.

Potency (0 to 100%; only for techniques that apply conditions or change stats): Potency is the chance of the conditions or stat changes being applied.

User Condition: The condition that the user receives (if Potency is successful)

Target Condition: The condition that the target receives (if Potency is successful)

### Recharge

Each technique has a "Recharge" value, which is how frequently it can be used. A value of 1 means it can be used again the next turn. A value of 2 or more means the user must wait that many turns to use it again.

### Elements

Most techniques have a single <a href="Type" class="wikilink" title="Type">Type</a>, drawn from the same types as tuxemon (so there are <a href="Earth" class="wikilink" title="Earth">Earth</a> tuxemon and <a href="Earth" class="wikilink" title="Earth">Earth</a> techniques, for example.)

A few rare techniques have two types.

A technique's type is usually only relevant to affect the damage it does, so while techniques that do not do damage still have types, this is for thematic purposes only.

## Range, Power and Damage

### Range

- **Special:** Any technique that does not involve an attack
- **Melee:** Multiply damage by User Melee and divide it by Target Armor
- **Ranged:** Multiply damage by User Ranged and divide it by Target Dodge
- **Touch:** Multiply damage by User Melee and divide it by Target Dodge
- **Reach:** Multiply damage by User Ranged and divide it by Target Armor
- **Reliable:** Multiply damage by 1

### Power and Damage

Multiply damage by the technique's Power.

A damaging technique does damage based on the below formula:

`   (User Melee or Ranged/Target Armor or Dodge OR 1 if Reliable) * (7 + User Level) * Technique Power * Weakness or Resistance Multiplier`

The Weakness or Resistance Multiplier is never lower than 0.25 or higher than 4.

A healing technique restores HP based on the below formula:

`   7 + (Level of the healed monster * Healing Power)`

### Targeting

A technique can target the user, a single enemy, the user and their ally (in a double battle), both enemies (in a double battle) or all members of either player's team (including those still in their Tuxeball).

An attack targeting both enemies in a double battle has its damage reduced to 75% of what it would be if there were only a single enemy.

### Effects

<x-ask query="effects"></x-ask>

### Order of effects

A technique's effects happen one after another, in the order they are listed in the technique file.

In practice, we aim for all techniques to follow this order:

1.  Removing or moving conditions, swapping or sharing HP, changing the technique's type, and disappearing or reappearing
2.  Doing damage
3.  Changing stats and recharge
4.  Giving conditions
5.  Healing
6.  Changing a tuxemon's type
7.  Leaving the battle

Conditions come before healing. <a href="Festering" class="wikilink" title="Festering">Festering</a> blocks healing, but if a technique gives a positive condition and then heals, it will clear Festering and therefore allow the monster to heal. 

# Related links

- <a href="Other_technique_ideas" class="wikilink" title="Other technique ideas">Other technique ideas</a>
- <a href="Technique_design_space" class="wikilink" title="Technique design space">Technique design space</a>
