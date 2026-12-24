---
title: Depth Charge
txmn_id: 205
blurb: The user dives underwater and then explodes upwards, dealing damage to the opponent.
completed:
- Complete
category:
- Melee
type_1:
- Water
sub_elements:
- Water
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
- Amphibian
- Bomber
- Water
sort: damage
sources:
- Jaskrendix
contributors:
- Jaskrendix
wiki_title: Depth Charge
---

<a href="Depth_Charge" class="wikilink" title="Depth Charge">Depth Charge</a> is diving underwater and it's followed by <a href="Strike" class="wikilink" title="Strike">Strike</a> where the monster explodes upwards. The monster is unable to dive if under the effect <a href="Stuck" class="wikilink" title="Stuck">Stuck</a> or <a href="Grabbed" class="wikilink" title="Grabbed">Grabbed</a>.
