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

By default, this amount is paid once for each of the player's monsters that damaged the defeated monster and has not fainted. If two monsters took part, the player wins twice as much.

A monster holding a <a href="Good_Penny" class="wikilink" title="Good Penny">Good Penny</a> doubles its own prize money.

A campaign can use a different rule by setting the game variable `method_money` to `conserved`. The amount is then paid only once, however many monsters took part, and a Good Penny doubles all of it.
