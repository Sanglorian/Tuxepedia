---
title: Power Theft
txmn_id: 256
blurb: The user steals some power, perhaps by gene exchange, and uses it to launch an attack of the enemy type.
completed:
- Complete
category:
- Touch
type_1:
- Aether
sub_elements:
- Normal
family:
- Simple
speed: Normal
accuracy: 1.0
power: 1
effects:
- type: move_type
  parameters:
  - enemy_monster
- type: damage
- type: give
  parameters:
  - softened
  - enemy_monster
target:
  enemy_monster: true
  enemy_team: false
  enemy_trainer: false
  own_monster: false
  own_team: false
  own_trainer: false
potency: 0.5
recharge: 1
animation_target: User
tags:
- Shapeshifter
- Pseudopod
sort: damage
sources:
- HippasusTwo
contributors:
- HippasusTwo
wiki_title: Power Theft
---

Intended for microbes, thieves, a fairly weak but reliable move (most monsters aren't going to be weak to themselves).
