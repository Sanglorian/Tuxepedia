---
title: Burrow Blast
txmn_id: 204
blurb: The user digs underground and reappears at a different location, striking the opponent with a burst of dirt and debris.
completed:
- Complete
category:
- Melee
type_1:
- Earth
sub_elements:
- Earth
family:
- Simple
speed: Normal
accuracy: 0.8
effects:
- type: disappear
  parameters:
  - strike
conditions:
- type: status
  parameters:
  - grabbed
  operator: not
- type: status
  parameters:
  - stuck
  operator: not
target:
  enemy_monster: true
  enemy_team: false
  enemy_trainer: false
  own_monster: false
  own_team: false
  own_trainer: false
potency: 1.0
recharge: 4
animation_target: User
tags:
- Ground
sort: damage
sources:
- Jaskrendix
contributors:
- Jaskrendix
wiki_title: Burrow Blast
---

<a href="Burrow_Blast" class="wikilink" title="Burrow Blast">Burrow Blast</a> is digging underground and it's followed by <a href="Strike" class="wikilink" title="Strike">Strike</a> where the monster reappears. The monster is unable to dig underground if under the effect <a href="Stuck" class="wikilink" title="Stuck">Stuck</a> or <a href="Grabbed" class="wikilink" title="Grabbed">Grabbed</a>.
