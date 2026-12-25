---
title: Fishing
section: rules
subsection: activities
contributors:
- Jaskrendix
- Sanglorian
wiki_title: Fishing
---

Fishing lets players facing a body of water start an encounter with a wild monster using a fishing rod (<a href="Fishing_Rod" class="wikilink" title="Fishing Rod">Fishing Rod</a>, <a href="Neptune" class="wikilink" title="Neptune">Neptune</a> or <a href="Poseidon" class="wikilink" title="Poseidon">Poseidon</a>).

Each rod has its own configuration that defines:

- odds of an encounter with each fishing attempt
- range of monsters that might be hooked, including possible levels
- presentation details (such as water tint and battle background)

When a fishing attempt begins, the game gathers all monsters that match the filters defined for the selected item.

Filters can be by: <a href="Morphing" class="wikilink" title="Morphing">Morphing</a> Stage, <a href="Body_Shape" class="wikilink" title="Body Shape">Body Shape</a>, <a href="Type" class="wikilink" title="Type">Type</a> and <a href="Tags" class="wikilink" title="Tags">Tag</a>. They can be weighted (for example, the Fishing Rod selects a <a href="Polliwog" class="wikilink" title="Polliwog">Polliwog</a> 70% of the time and a <a href="Piscine" class="wikilink" title="Piscine">Piscine</a> 30% of the time.

## Example Entry

``` yaml
fishing_rod:
  trigger: 0.6
  lower_bound: 5
  upper_bound: 15
  exp_req_mod: 2.0
  stages:
    - basic
  shapes:
    - polliwog
    - piscine
  shape_weights:
    polliwog: 0.7
    piscine: 0.3
  animation_color: [0, 105, 148]
  environment:
    default: ocean
    night: night_ocean
  held_items: {}
```

The **trigger** field means only 60% of casts actually result in an encounter.

The **lower_bound** and **upper_bound** limits ensure the monster's level will be between levels 5 and 15.

**exp_req_mod** means the monster will, if defeated, give double XP.

**shape_weights** makes Polliwogs more common than Piscine ones.

If **types** or **tags** appeared, then only monsters of those types/tags would appear.

**animation_color** tints the fishing splash.

**environment** dictates the battle (including one option for day and another for night).

**held_items** allows for a chance for the monster to be holding a held item.

### Fishing Rod

It'll catch a <a href="Polliwog" class="wikilink" title="Polliwog">Polliwog</a> or a <a href="Piscine" class="wikilink" title="Piscine">Piscine</a> Tuxemon in the <a href="Basic" class="wikilink" title="Basic">Basic</a> evolution stage in a level range (5, 15).

**Can catch:**

<x-ask query="monsters" body_shape="Polliwog,Piscine" stage="Basic"></x-ask>

### Neptune

It'll catch a <a href="Polliwog" class="wikilink" title="Polliwog">Polliwog</a> or a <a href="Piscine" class="wikilink" title="Piscine">Piscine</a> Tuxemon in the <a href="Basic" class="wikilink" title="Basic">Basic</a> or <a href="Stage1" class="wikilink" title="Stage1">Stage1</a> evolution stage in a level range (15, 25).

**Can catch:**

<x-ask query="monsters" body_shape="Polliwog,Piscine" stage="Basic,Stage1"></x-ask>

### Poseidon

It'll catch a <a href="Polliwog" class="wikilink" title="Polliwog">Polliwog</a>, <a href="Piscine" class="wikilink" title="Piscine">Piscine</a> or a <a href="Leviathan" class="wikilink" title="Leviathan">Leviathan</a> Tuxemon in the <a href="Standalone" class="wikilink" title="Standalone">Standalone</a>, <a href="Stage1" class="wikilink" title="Stage1">Stage1</a> or <a href="Stage2" class="wikilink" title="Stage2">Stage2</a> evolution stage in a level range (25, 35).

**Can catch:**

<x-ask query="monsters" body_shape="Polliwog,Piscine,Leviathan" stage="Standalone,Stage1,Stage2"></x-ask>
