---
title: Technical Manual
item_category:
- Technique Teaching Item
type: (Element)
usable_in:
- world
description: Technique Manual that teaches the X technique.
consumable: true
variant_name: 'TM: {name}'
variants:
- technique: all_in
  sprite: Generic
  place: dojo_of_the_elements
  obtain: Awarded by Saturn after battle
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - leadership:fury
    operator: is
- technique: blade
  sprite: Generic
  place: dojo_of_the_elements
  obtain: Awarded by Hephaestus after battle
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - sharp:steel
    operator: is
- technique: panjandrum
  sprite: Generic
  place: dojo_of_the_elements
  obtain: Awarded by Hermes after battle
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - gadgets:calamity:bomber
    operator: is
- technique: shadow_boxing
  sprite: Generic
  place: dojo_of_the_elements
  obtain: Awarded by Orion after battle
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - fists:darkness
    operator: is
- technique: scope
  sprite: Generic
  place: dojo_of_the_elements
  obtain: Awarded by Ares after battle
  cost: 2500
- technique: avalanche
  sprite: Earth
  place: cotton_town
  obtain: Sold by Scoop vendor
  cost: 2000
  conditions:
  - type: base
    parameters:
    - tags
    - calamity:ice:rock
    operator: is
- technique: blossom
  sprite: Wood
  place: cotton_town
  obtain: Sold by Scoop vendor
  cost: 1000
  conditions:
  - type: base
    parameters:
    - tags
    - plant:healing:bug
    operator: is
- technique: frostbite
  sprite: Water
  place: candy_town
  obtain: Sold by Scoop vendor
  cost: 2000
  conditions:
  - type: base
    parameters:
    - tags
    - bite:ice
    operator: is
- technique: supernova
  sprite: Fire
  place: candy_town
  obtain: Sold by Scoop vendor
  cost: 2000
  conditions:
  - type: base
    parameters:
    - tags
    - celestial:light
    operator: is
- technique: magnetic_body
  sprite: Metal
  place: candy_town
  obtain: Sold by Scoop vendor
  cost: 2000
  conditions:
  - type: base
    parameters:
    - tags
    - machine:steel:electricity
    operator: is
- technique: acid
  sprite: Generic
  place: candy_town
  obtain: Sold by Scoop vendor
  cost: 2000
- technique: leaf_barrage
  sprite: Wood
  place: candy_town
  obtain: Found behind Hospital
  cost: 2000
  conditions:
  - type: base
    parameters:
    - tags
    - plant
    operator: is
- technique: ice_shield
  sprite: Water
  place: mansion
  obtain: Found in basement
  conditions:
  - type: base
    parameters:
    - tags
    - ice:soldier:shielded
    operator: is
- technique: ubuntu
  sprite: Generic
  place: mansion
  obtain: Found on top floor
  conditions:
  - type: base
    parameters:
    - tags
    - shapeshifter
    operator: is
- technique: altitude
  sprite: Earth
  place: sea_route_c
  obtain: Found on island
  conditions:
  - type: base
    parameters:
    - tags
    - bird
    operator: is
- technique: salamander
  sprite: Fire
  place: dragons_cave
  obtain: Found on ground
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - amphibian:flame:toxic
    operator: is
- technique: surf
  sprite: Water
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - water
    operator: is
- technique: solar_synthesis
  sprite: Wood
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - plant:light
    operator: is
- technique: vorpal
  sprite: Metal
  obtain: Not present in any game
- technique: blood_bond
  sprite: Water
  place: leather_town
  obtain: Given by the old man in the museum if your favourite monster is Rockitten (he gives only one TM)
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - love
    operator: is
- technique: mudslide
  sprite: Earth
  place: leather_town
  obtain: Given by the old man in the museum if your favourite monster is Agnite (he gives only one TM)
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - ground
    operator: is
- technique: egg_smash
  sprite: Generic
  place: leather_town
  obtain: Given by the old man in the museum if your favourite monster is Tweesher (he gives only one TM)
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - food:bird:amphibian
    operator: is
- technique: sleep_bomb
  sprite: Generic
  place: leather_town
  obtain: Given by the old man in the museum if your favourite monster is Nut (he gives only one TM)
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - bomber
    operator: is
- technique: healing_herb
  sprite: Wood
  place: leather_town
  obtain: Given by the old man in the museum if your favourite monster is Lambert (he gives only one TM)
  cost: 2500
  conditions:
  - type: base
    parameters:
    - tags
    - plant
    operator: is
effects:
- type: learn_tm
  parameters:
  - '{name}'
conditions:
- type: has_tech
  parameters:
  - '{name}'
  operator: not
sort: utility
behaviors:
  resellable: true
sources:
- Tamashihoshi
- Sanglorian
source_explanation: Sprite by tamashihoshi. Colors tweaked by Sanglorian, possibly others?
contributors:
- Sanglorian
wiki_title: Technical Manual
---

A **Technical Manual** is an item from which you can learn a technique. It is consumed on use. See also <a href="Move_Module" class="wikilink" title="Move Module">Move Modules</a>, which teach a random technique.
