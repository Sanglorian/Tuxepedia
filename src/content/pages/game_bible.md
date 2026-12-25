---
title: Game Bible
section: about
subsection: project
contributors:
- Jaskrendix
- Sanglorian
- Adam Chevalier
anonymous_edits: 2
wiki_title: Game Bible
---

The game bible is intended to be an authoritative, up-to-date record of the community's agreed plan for the project. It is not the documentation for the actual game itself.

Auto-generated documentation of the Tuxemon codebase can be found here: <http://docs.tuxemon.org/>

# To Add

- Leveling up
- Buying and selling items (distribution, price, etc.)
- Random encounter rates
- Money gained and lost from trainers after battles won or lost

# The Project

To create an open source monster catching, collecting and battling game in Python, to run on Windows, Mac, Linux and Android devices.

The flow on from this is that:

- The Tuxemon game engine can be used for other games
- The Tuxemon game engine can be used for sequels ("Tuxemon the Game" becomes "Tuxemon Episode 1", and we can go <a href="Beyond_Episode_1" class="wikilink" title="Beyond Episode 1">Beyond Episode 1</a>)
- The Tuxemon monsters, characters, places, techniques and so on can be used in other media
- The Tuxemon community is supportive and fun

Tuxemon was begun by <a href="ShadowApex" class="wikilink" title="ShadowApex">ShadowApex</a> in 2012.

## Objectives

Tuxemon is ...

### Legal

Tuxemon should not breach anyone's copyright, trade marks or patents. It must not use other people's work, including adaptations of other people's work, unless those works in the public domain or are under free and open copyright licenses like Creative Commons Attribution, Creative Commons Attribution-ShareAlike, and CC0.

### Versatile

Tuxemon should be easy to modify, so people can create their own creatures, items, techniques, stories, music, etc., and insert them into the game. Within the main story, <a href="The_Spyder_in_the_Cathedral" class="wikilink" title="The Spyder in the Cathedral">The Spyder in the Cathedral</a>, there is even the <a href="Hunting_Grounds" class="wikilink" title="Hunting Grounds">Hunting Grounds</a> that make inserting some of these things easier.

### Original

Tuxemon draws inspiration from a number of monster battling games, but it is not a direct clone of any of them.

### Democratic

As a project by the community, for the community, Tuxemon's creation should be directed by the volunteers who have contributed to its development. This means both respecting volunteers who disagree with a proposal, and respecting the volunteers who made the proposal.

## The Forums

[GitHub Discussions](https://github.com/Tuxemon/Tuxemon/discussions)

[Old forum](https://forum.tuxemon.org/) - some of the posts are recoverable through the Wayback Machine.

## Github

[Github page](https://github.com/Tuxemon/Tuxemon)

Create a branch for every set of changes you make to the project (do not just let them build up into one big pull request).

## The Wiki

The wiki should be the main repository of information, assets, and so on for the Tuxemon project.

A previous version of this wiki is archived at <a href="http://tuxemon.referata.com" class="wikilink" title="Referata">Referata</a>.

### Tools

A Python script (stored in the git repository) can download the images for specified tuxemon on the wiki, allowing for easy importing into the game.

### Related projects

There are other open source projects working on monster catching games. Many of Catch Challenger's assets have been added to the Tuxemon wiki.

See <a href="Related_Projects" class="wikilink" title="Related Projects">Related Projects</a> for more.

See also <a href="Similar_Games" class="wikilink" title="Similar Games">Similar Games</a> for proprietary examples of monster catching games, with reviews and reflections from Tuxemon project participants.

# Contributing

See <a href="How_to_Contribute" class="wikilink" title="How to Contribute">How to Contribute</a>

## Licensing

Posting any contributions (explicitly described as such) to this game on this web forum is a tacit acceptance of the fact that you are placing them under the Creative Commons Attribution-ShareAlike 4.0 International or any later version. You maintain your own full rights to the contributions, and may continue to do whatever you, the owner, wish to do with them, but you have given us the right to use them under the limitations of the CC BY-SA 4.0. You can read the details of the Creative Commons license here: <https://creativecommons.org/licenses/by-sa/4.0/>

## Maps

- <a href="Creating_Maps" class="wikilink" title="Tutorial: Creating your own maps">Tutorial: Creating your own maps</a>
- <a href="Creating_Map_Events" class="wikilink" title="Event Handling">Event Handling</a>

## Tuxemon

- <a href="Creating_Creatures" class="wikilink" title="Creating Creatures">Creating Creatures</a>
- <a href="Monster_Maker" class="wikilink" title="Monster Maker">Monster Maker</a>

# Story

Tuxemon has a main story, but it should be easy to create new stories and add them (see "versatile", above).

## Region

There are many ideas for <a href="The_Region" class="wikilink" title="The Region">The Region</a> that is the location of the first Tuxemon game.

The region is currently unnamed.

## Maps

Tuxemon supports maps created with [Tiled](http://www.mapeditor.org/).

### Tilesets

Tiles are 16x16 pixels. You can use any of the many <a href=":Category:Tileset" class="wikilink" title="tilesets">tilesets</a> that we have on the wiki, or design your own.

### Map design

There should be one sign for each map transition. These are in the form:

dialogue 1: "Name of Location: Slogan for Location" dialogue 2: \<- Name of Location --- Name of Location -\>

Use ^ for North and v for South.

If long grass appears on the map, you need to specify the encounters for that map in a JSON file. Likewise if water is reachable on the map. Surfing on and fishing in water always carries the chance of an encounter, even if it's in a settlement.

### Map implementation in Tiled

All objects (events and collisions) should be rectangles (drawn with the rectangle tool) or straight lines (drawn with just two points), not polylines, polygons or other shapes.

Animations are supported.

### Types of location

All locations can have water.

#### Land routes

- 20x40 or 40x40 squares
- Long grass with encounters
- Trainer battles

#### Sea routes

- 20x40 squares
- Trainer battles
- Encounters while surfing
- Any land could have long grass

#### Dungeons

- 20x40 squares or 40x40 squares
- Trainer battles
- Encounters while walking anywhere

#### Settlements

- 20x40 squares or 40x40 squares
- No trainer battles
- No long grass

#### Interiors

- Any size
- Should have a back wall of two or three squares in height
- Side walls optional (style varies)
- Trainer battles okay, if it's a type of building that makes sense for them

### Buildings

Each settlement should have some or all of the following:

#### Scoop Store

This is a general store.

#### Cathedral Center

This is a government-run building funded by your taxes, but it is increasingly becoming corporatised. For example, to receive healing you have to sit through an advertisement - unless you're a <a href="Gold_Pass" class="wikilink" title="Gold Pass">Gold Pass</a> holder. Gold Passes cost \$1 more than the maximum wallet capacity in the game, and entitle you to all the services that used to be free.

<a href="Cathedral_ads" class="wikilink" title="Cathedral ads">Cathedral ads</a>

At higher <a href="difficulties" class="wikilink" title="difficulties">difficulties</a>, the Centers would charge for healing instead of playing ads.

**Other services:**

- <a href="Renaming" class="wikilink" title="Renaming">Renaming</a>
- <a href="Retraining" class="wikilink" title="Retraining">Retraining</a>
- Daycare
- <a href="Taste" class="wikilink" title="Tastes">Tastes</a>-Changing
- <a href="Breeding" class="wikilink" title="Breeding">Breeding</a>

All are restricted to Gold Pass holders, so ordinary citizens end up providing these services in their own homes.

#### Pillar HQ

The pillars are the five major corporations in this region. Their HQs are where most of their staff are based.

#### Cafe

These are informal meeting places, where you can re-battle trainers you've already fought, get new apps for your phone, get taught new techniques, trade tuxemon and receive free (and ad-free) healing.

# Soundtrack and Sound Effects

The game has a <a href="Soundtrack" class="wikilink" title="Soundtrack">Soundtrack</a>, which is currently mostly non-original music sourced from Open Game Art. There is no objection to having original music, but it hasn't been contributed so far.

OGG is the preferred format for music and sound files, but WAV and MP3 are also permitted.

# Terminology

- *Type* or *Element*
- *Morphing* or *evolving* is what tuxemon do when they change from one life stage to another
- A single example of a creature is called an **individual** or a **character**. For example, "<a href="Beachcomber" class="wikilink" title="Beachcomber">Beachcomber</a> Harry's level 5 <a href="Memnomnom" class="wikilink" title="Memnomnom">Memnomnom</a>" is an individual creature.
- A *variety* or *species* is all creatures of that category. For example, "<a href="Memnomnom" class="wikilink" title="Memnomnom">Memnomnom</a>" is a variety of tuxemon.
- A *family* of creatures is a variety and all its morphs. For example, <a href="Memnomnom" class="wikilink" title="Memnomnom">Memnomnom</a>, <a href="Miaownolith" class="wikilink" title="Miaownolith">Miaownolith</a>, <a href="Criniotherme" class="wikilink" title="Criniotherme">Criniotherme</a> and <a href="Pyraminx" class="wikilink" title="Pyraminx">Pyraminx</a> are all varieties in the "<a href="Memnomnom_family" class="wikilink" title="Memnomnom family">Memnomnom family</a>".

# Creatures

<a href="Creatures" class="wikilink" title="Creatures">Creatures</a>, also called **tuxemon** or **monsters**, are the beings that the protagonist catches and battles.

We currently have complete sprites for over a hundred creatures, including all that we need for the game. Others are always welcome.

## Variety

Creatures of a particular variety have a number of things in common:

- <a href="Species_Stats" class="wikilink" title="Species Stats">Species Stats</a>
- <a href="Type" class="wikilink" title="Type">Type</a> or Types
- <a href="Body_Type" class="wikilink" title="Body Type">Body Type</a>
- <a href="ID_Number" class="wikilink" title="ID Number">ID Number</a>
- <a href="Blurb" class="wikilink" title="Blurb">Blurb</a>
- <a href="Life_Stage" class="wikilink" title="Life Stage">Life Stage</a>
- <a href="Call" class="wikilink" title="Call">Call</a>
- <a href="Species_Name" class="wikilink" title="Species Name">Species Name</a>
- <a href="Techniques" class="wikilink" title="Techniques">Techniques</a> that are available to learn
- What they <a href="Morphing" class="wikilink" title="morph from and morph into">morph from and morph into</a>, and the circumstances of that morphing

## Stats

An individual tuxemon's <a href="Stats" class="wikilink" title="stats">stats</a> are calculated in a formula that accounts for four factors:

- <a href="Species_Stat" class="wikilink" title="Species Stat">Species Stat</a>: The universal stat for that species, based on its <a href="Body_Type" class="wikilink" title="Body Type">Body Type</a>, <a href="Sub-Element" class="wikilink" title="Sub-Element">Sub-Element</a> and <a href="Life_Stage" class="wikilink" title="Life Stage">Life Stage</a>.
- <a href="Taste" class="wikilink" title="Taste">Taste</a>: One of ten tastes that increase or decrease stats by 10%.
- <a href="Level" class="wikilink" title="Level">Level</a>: Which level the tuxemon is.

There are six stats:

- **Speed:** The higher your Speed, the quicker you act in a round.
- **Melee:** Increased damage from melee techniques
- **Armour:** Reduced damage from melee techniques
- **Ranged:** Increased damage from ranged techniques
- **Dodge:** Reduced damage from ranged techniques
- **HP:** How much damage you can take

## Techniques

<a href="Techniques" class="wikilink" title="Techniques">Techniques</a> are discrete attacks, blocks, tricks and other manoeuvres that tuxemon perform in combat. Every tuxemon knows between one and four techniques. Each creature learns techniques based on their variety. Some techniques are learned from leveling up ("nature techniques"), others require training ("nurture techniques"). That training can either come from an expensive, one-use <a href="Combat_Codex" class="wikilink" title="Combat Codex">Combat Codex</a> or from another creature that also knows that technique (<a href="Technique_Teachers" class="wikilink" title="Technique Teachers">Technique Teachers</a>).

## Types

<a href="Techniques" class="wikilink" title="Techniques">Techniques</a> and <a href="monsters" class="wikilink" title="monsters">monsters</a> have one or two types, reflecting their nature, behaviour and structure. Tuxemon has five types - <a href="Fire" class="wikilink" title="Fire">Fire</a>, <a href="Earth" class="wikilink" title="Earth">Earth</a>, <a href="Metal" class="wikilink" title="Metal">Metal</a>, <a href="Water" class="wikilink" title="Water">Water</a> and <a href="Wood" class="wikilink" title="Wood">Wood</a> - and the non-type of <a href="Aether" class="wikilink" title="Aether">Aether</a>.

A creature's type determines which type of techniques it is **vulnerable towards**, and which it is **tough against**. For example, a Wood creature that is hit by a Metal technique takes double damage. If it were hit by a Water technique, it would instead take half damage.

Techniques can also have the Aether type, which means that they take the type(s) of their user.

### Damage Multipliers

When a technique is used on a monster, the type(s) of the technique is compared to the type(s) of the monster. In some cases, this results in the technique's damage being multiplied or divided.

## Sprites

Tuxemon have four sprite sets:

- **Front Sprite:** This 64x64 pixel sprite is what appears in the tuxemon's <a href="Tuxepedia" class="wikilink" title="Tuxepedia">Tuxepedia</a> entry, the individual creature's info page, and when you face the tuxemon in battle.
- **Back Sprite:** This 64x64 pixel sprite is what appears when the tuxemon faces a creature in battle.
- **Face Sprites:** These two 24x24 pixel sprites make an animation, which is used in menus to provide a readily-identifiable icon for the tuxemon.
- **Overland Sprites:** These 16x24 pixel sprites make walking animations, which are used if the tuxemon is ever wandering around the <a href="Overworld" class="wikilink" title="Overworld">Overworld</a> (i.e. the map). There are generic overland sprite sets that can be used for any tuxemon that need overland sprites that do not have their own.

At this time, there are no palette swaps, like for shiny and genetically engineered Creos in <a href="EvoCreo" class="wikilink" title="EvoCreo">EvoCreo</a>.

## Morphing

*Main article:* <a href="Morphing" class="wikilink" title="Morphing">Morphing</a>

## Capturing tuxemon

*Main article:* <a href="Capturing" class="wikilink" title="Capturing">Capturing</a>

<span class="thumb"><img src="/files/Capture%201.gif" alt="" title="Capture_1.gif" width="300" /></span> <span class="thumb"><img src="/files/Capture%203.gif" alt="" title="Capture_3.gif" width="300" /></span> <a href="Capture_Device" class="wikilink" title="Capture Device">Capture Devices</a> can be used in battle to attempt to capture the tuxemon you are fighting (only if the tuxemon does not currently have a trainer). The device is consumed regardless of whether the capture is successful.

## Fusions

Fusions, based on a similar system to that used by [Alex Onsager](http://pokemon.alexonsager.net/), are a key part of the main plot but are not yet implemented. They would take the face of one tuxemon and the body of another, and apply the palette of the face to the rest of the body.

The Onsager technique adjusts the size of the face before applying it, meaning it can no longer be displayed at its native pixel size. We haven't resolved this problem yet.

Some <a href=":Category:Fusion" class="wikilink" title="manual fusions">manual fusions</a> have been created as proofs of concept.

## Threats

Although not yet fully developed, there is an idea that some entities may be able to be battled, but will not be tuxemon. For example, your tuxemon may fight a martial artist, a killer robot, or a gunslinger.

These would not be able to be caught (so they don't need back or face sprites), but would otherwise behave like tuxemon.

# Battle

## Order

*Main article:* <a href="Combat_Order" class="wikilink" title="Combat Order">Combat Order</a>

Combat actions are sorted by category (healing, swapping, attacking, etc) and monster <a href="Speed" class="wikilink" title="Speed">Speed</a>.

To ensure that multiplayer is compatible, rules can't be things like "Protagonist goes first".

## Dual Duels

A couple of places in the story anticipate that double battles will exist. On <a href="Route_5" class="wikilink" title="Route 5">Route 5</a> the <a href="Little_Heirs" class="wikilink" title="Little Heirs">Little Heirs</a> and the <a href="Dynamic_Dynasts" class="wikilink" title="Dynamic Dynasts">Dynamic Dynasts</a> represent two trainers each, and at <a href="Omnichannel_HQ" class="wikilink" title="Omnichannel HQ">Omnichannel HQ</a> it's expected that you'll team up with your <a href="Rivals" class="wikilink" title="Rivals">Rivals</a> to fight a series of double battles. <a href=":Category:Duo" class="wikilink" title=":Category:Duo">:Category:Duo</a> is the category for sprites for double battles.

# People

The humans of the world - the <a href="protagonist" class="wikilink" title="protagonist">protagonist</a> and any NPCs. These fall into two classes: ordinary people and <a href="trainers" class="wikilink" title="trainers">trainers</a>. These behave differently.

Regardless, all people have a <a href="profession" class="wikilink" title="profession">profession</a>, which determines their overland sprite and (if they are trainers) their battle sprite. They also all have dialogue. Trainers will also have a team, which is the tuxemon that they carry with them that they will battle you with.

There are currently sprites for dozens of professions.

## Templates

Trainers are written in the following template:

Profession FIRSTNAME:

- Dialogue when first confronted
- Team of tuxemon
- Dialogue when defeated

No dialogue is needed if the trainer defeats the protagonist, because the protagonist just blacks out.

Ordinary people are written in the following template:

Profession FIRSTNAME:

- Dialogue
- If dialogue is different after the first conversation, subsequent dialogue goes here

## Character Maker

The <a href="Character_Maker" class="wikilink" title="Character Maker">Character Maker</a> allows you to design an overland sprite by picking and choosing different features.

# Items

The protagonist has money, most of which comes from defeating other trainers in battle. This money can be used to buy certain <a href="item" class="wikilink" title="item">items</a>; other items come from completing quests, or are found by exploring the map.

# Code, Programming and Technical

- The game is nominally 256 x 144 pixels, but is displayed at five times that size. Text is displayed at a higher resolution (so "five pixel high" text is actually 25 pixels high, with all the detail and nuance that that suggests).

## Features

- In-game language translations
- Allows up to three save files (for that retro GameBoy experience).

## Combat

- <a href="Combat_State_Overview" class="wikilink" title="Combat State Overview">Combat State Overview</a>
- <a href="Combat_AI" class="wikilink" title="Combat AI">Combat AI</a>

## Networking

- <a href="Neteria_Networking" class="wikilink" title="Neteria Networking">Neteria Networking</a>

## Tuxemon Mobile Controller Project

Would allow you to use your Android phone or tablet as a controller for Tuxemon.

# Related (open source) projects

- [Catch Challenger](http://catchchallenger.first-world.info/) (and accompanying [datapack](https://github.com/alphaonex86/CatchChallenger-datapack))
