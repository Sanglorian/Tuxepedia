---
title: Mystic Blending
txmn_id: 139
blurb: The user becomes one with its surroundings and its foe, healing itself.
completed:
- Complete
category:
- Special
type_1:
- Earth
sub_elements:
- Cosmic
family:
- Exotic
speed: Normal
accuracy: 1.0
effects:
- type: give
  parameters:
  - recover
  - own_monster
- type: give
  parameters:
  - focused
  - enemy_monster
- type: healing
  parameters:
  - own_monster
target:
  enemy_monster: false
  enemy_team: false
  enemy_trainer: false
  own_monster: true
  own_team: false
  own_trainer: false
healing_power: 3
potency: 1.0
recharge: 4
animation_target: Target
tags:
- Healing
- Mental
sort: damage
sources:
- Jaskrendix
contributors:
- Jaskrendix
- Sanglorian
wiki_title: Mystic Blending
---
