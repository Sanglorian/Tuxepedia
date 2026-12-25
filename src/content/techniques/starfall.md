---
title: Starfall
txmn_id: 56
blurb: A shower of celestial bodies descends upon the opponent, inflicting damage and stripping them of blessings.
completed:
- Complete
category:
- Ranged
type_1:
- Water
sub_elements:
- Cosmic
family:
- Simple
speed: Normal
accuracy: 1.0
power: 1.25
effects:
- type: remove
  parameters:
  - positive
  - enemy_monster
- type: damage
- type: give
  parameters:
  - focused
  - own_monster
target:
  enemy_monster: true
  enemy_team: false
  enemy_trainer: false
  own_monster: false
  own_team: false
  own_trainer: false
potency: 1.0
recharge: 2
animation_target: Middle of the screen
tags:
- Darkness
- Celestial
- Weather
sort: damage
sources:
- Sanglorian
- Superpowers Asset Packs
source_explanation: Technique by Sanglorian. "Lightning bolt" animation by Superpowers Asset Packs.
contributors:
- Jaskrendix
- Sanglorian
wiki_title: Starfall
---
