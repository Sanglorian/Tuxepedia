---
title: Combat AI
section: trainers
subsection: details
contributors:
- Sanglorian
wiki_title: Combat AI
---

In battle, wild monsters and other trainers choose their actions with a scoring system.

## How a technique is chosen

Every available technique is scored against the opponents it could target, accounting for power, accuracy and type effectiveness. The settings also control how random the choice is: whether the best-scoring technique is always picked, or only picked more often.

## Trainers

Trainers will use items based on their monsters' HP and conditions.

There are also overrides, for example a trainer can be instructed to use a set technique on turn 1 or when HP is low. 

## Changing the AI

Settings are in the `mods` folder:

- `ai_techniques.yaml`: how techniques are scored. There can be separate settings for a trainer or a wild species.
- `ai_opponent.yaml`: how opponents are scored.
- `ai_items.yaml`: when trainers use each item.
- `ai_trainers.yaml`: set tactics for particular trainers.

The code is in <https://github.com/Tuxemon/Tuxemon/tree/development/tuxemon/ai>.
