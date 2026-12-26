---
title: Cureall
item_category:
- Medicine
target:
- player
cost: 1500
usable_in:
- world
- combat
description: Heals your tuxemon to full health and removes any conditions.
consumable: true
spyder_campaign: Found in Cotton Tunnel and Route A (boxes); given after the bee-sting event at Cott's Candy Inn; given randomly by Eliane in Candy Town; sold at Leather, Flower, Timber, and Candy Scoop
effects:
- type: restore
- type: heal
  parameters:
  - '1.0'
  - percentage
conditions:
- type: current_hp
  parameters:
  - <
  - '1.0'
  operator: is
- type: current_hp
  parameters:
  - '>'
  - '0'
  operator: is
sort: potion
behaviors:
  resellable: true
sources:
- Josepharaoh99
- Sanglorian
source_explanation: Sprite by josepharaoh99. Adapted by Sanglorian.
contributors:
- Jaskrendix
- Sanglorian
wiki_title: Cureall
---
