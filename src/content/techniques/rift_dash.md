---
title: Rift Dash
txmn_id: 206
blurb: The user creates a temporary rift in space and dashes through it, reappearing at a different location and striking the opponent with a swift attack.
completed:
- Complete
category:
- Melee
type_1:
- Metal
sub_elements:
- Lightning
- Cosmic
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
- Machine
- Electricity
- Speed
sort: damage
sources:
- Jaskrendix
contributors:
- Jaskrendix
wiki_title: Rift Dash
---

<a href="Rift_Dash" class="wikilink" title="Rift Dash">Rift Dash</a> is creating a temporary rift in space and it's followed by <a href="Strike" class="wikilink" title="Strike">Strike</a> where the monster reappears. The monster is unable to create a temporary rift if under the effect <a href="Stuck" class="wikilink" title="Stuck">Stuck</a> or <a href="Grabbed" class="wikilink" title="Grabbed">Grabbed</a>.
