---
title: Prize Money
section: rules
subsection: battle
wiki_title: Prize Money
---

When the player defeats another trainer's monster, they win **prize money**. 

Formula:

`   Monster's Level * Money Modifier`

Money Modifier is set for each monster separately, via the `add_monster` event action.

How many times this is paid depends on the campaign's money method.

## Money methods

| | Conserved | Participant scaled |
|----|----|----|
| **Used by** | <a href="The_Spyder_in_the_Cathedral" class="wikilink" title="The Spyder in the Cathedral">The Spyder in the Cathedral</a> | Any campaign that doesn't choose a method |
| **Paid** | Once for each monster defeated | Once for each of the player's monsters that damaged the defeated monster |
| **If two monsters took part** | Normal amount | Twice the normal amount |
| **If a monster that took part has fainted** | Makes no difference | Not paid for that monster |
| **<a href="Good_Penny" class="wikilink" title="Good Penny">Good Penny</a> held by a monster that took part** | Doubles the whole amount (a second one has no effect) | Doubles that monster's share only |
| **<a href="Good_Penny" class="wikilink" title="Good Penny">Good Penny</a> held by the defeated monster** | No effect | Doubles the whole amount |
| **`method_money` value** | `conserved` | `participant_scaled` |

A campaign chooses its method by setting the game variable `method_money` when it starts. The choice is saved with the game.
