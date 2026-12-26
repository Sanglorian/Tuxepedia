---
title: Changeling
txmn_id: 183
blurb: The user undergoes a transformation, healing its wounds in the process.
category:
- Special
type_1:
- Wood
sub_elements:
- Cosmic
family:
- Condition imposer
speed: Normal
accuracy: 1.0
effects:
- type: give
  parameters:
  - recover
  - own_monster
- type: switch
  parameters:
  - own_monster
  - cosmic
target:
  enemy_monster: false
  enemy_team: false
  enemy_trainer: false
  own_monster: true
  own_team: false
  own_trainer: false
potency: 1.0
recharge: 4
animation_target: User
tags:
- Shapeshifter
sort: damage
sources:
- Sanglorian
contributors:
- Jaskrendix
- Sanglorian
wiki_title: Changeling
---
