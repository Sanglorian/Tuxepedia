---
title: Morphing
section: monsters
subsection: other
contributors:
- HippasusTwo
- Jaskrendix
- Sanglorian
wiki_title: Morphing
---

<figure class="thumb">
<img width="300" src="/files/Jl2ESeg.gif" title="Jl2ESeg.gif" />
</figure>

Most monsters can **morph** or **evolve**, turning from one variety to another. This morphing is typically one-way and permanent, but that does not have to be the case. No monster permanently morphs more than twice; some monsters only morph once or never.

The process by which a tuxemon enters a new <a href="Life_Stage" class="wikilink" title="Life Stage">Life Stage</a>. Can be permanent or temporary.

## Discussion on Github

- <https://github.com/Tuxemon/Tuxemon/issues/540>

Has some thoughts that haven't been reproduced here yet.

## Current implementation

Whether a monster can morph is checked:
* When it levels up
* When it has walked far enough (if it morphs by steps)
* When an item is used on it. 

If a monster levels up in battle, the morph happens after the battle. In all cases, the player has the option to cancel the morph.

A monster that morphs keeps its level, experience points, tastes, IVs, Training Points, bond, techniques, held item and custom name (if any).

### Leveling up

In this model, a tuxemon changes Life Stage when they reach a certain level or, if their morph is stopped then, at any subsequent level.

### Conditional morphing

In this model, a tuxemon changes Life Stage when some special condition is met. They may also be required to be a certain level.

- Tuxemon of different genders may morph into different tuxemon, or only one gender may morph. For example, <a href="Aerodin" class="wikilink" title="Aerodin">Aerodin</a> morph from level 24 - into <a href="Aerostag" class="wikilink" title="Aerostag">Aerostag</a> if male and <a href="Aerodeer" class="wikilink" title="Aerodeer">Aerodeer</a> if female.
- Tuxemon may morph when levelling up, but only if a tuxemon of a particular <a href="Type" class="wikilink" title="Type">Type</a> is in the same party. For example, <a href="Vivipere" class="wikilink" title="Vivipere">Vivipere</a> requires a Wood type to be in their team to morph into <a href="Viviphyta" class="wikilink" title="Viviphyta">Viviphyta</a>.
- Tuxemon may morph when levelling up, but into a different tuxemon depending on their <a href="Stats" class="wikilink" title="Stats">Stats</a>. For example, <a href="Katacoon" class="wikilink" title="Katacoon">Katacoon</a> evolves into <a href="Sumchon" class="wikilink" title="Sumchon">Sumchon</a> if its <a href="Stats" class="wikilink" title="Stats">Speed</a> Stat is higher than its <a href="Stats" class="wikilink" title="Stats">Dodge</a> Stat, and into <a href="Bugnin" class="wikilink" title="Bugnin">Bugnin</a> if the opposite is true, and into <a href="Dynastor" class="wikilink" title="Dynastor">Dynastor</a> if they are tied.
- <a href="Fuzzlet" class="wikilink" title="Fuzzlet">Fuzzlet</a> morphs into <a href="Fuzzina" class="wikilink" title="Fuzzina">Fuzzina</a> when its <a href="Bonding" class="wikilink" title="Bonding">bond</a> is 80 or more.
- Tuxemon may morph when leveling up inside a building, or only when outside. For example, <a href="Vivipere" class="wikilink" title="Vivipere">Vivipere</a> morphs into <a href="Vivitrans" class="wikilink" title="Vivitrans">Vivitrans</a> inside a building.
- Tuxemon may morph when leveling up if they know a particular technique. For example, <a href="Vivipere" class="wikilink" title="Vivipere">Vivipere</a> morphs into <a href="Vivicinder" class="wikilink" title="Vivicinder">Vivicinder</a> if it knows <a href="Salamander" class="wikilink" title="Salamander">Salamander</a>.
- Tuxemon may morph when leveling up at a particular time of day, or in a particular season. For example, <a href="Cackleen" class="wikilink" title="Cackleen">Cackleen</a> morphs into <a href="Brumi" class="wikilink" title="Brumi">Brumi</a> at night, and <a href="Chromeye" class="wikilink" title="Chromeye">Chromeye</a> has a different morph for each season.
- Tuxemon may morph after walking a certain number of steps. For example, <a href="Chenipode" class="wikilink" title="Chenipode">Chenipode</a> morphs into <a href="Exapode" class="wikilink" title="Exapode">Exapode</a> after 2,500 steps.
- Tuxemon may morph when leveling up if they have a particular taste. For example, <a href="Claymorior" class="wikilink" title="Claymorior">Claymorior</a> morphs into <a href="Regalance" class="wikilink" title="Regalance">Regalance</a> if it has the Hearty taste.
- Tuxemon may morph when leveling up if a particular tuxemon is in the same party. For example, <a href="Duggot" class="wikilink" title="Duggot">Duggot</a> morphs into <a href="Breem" class="wikilink" title="Breem">Breem</a> if <a href="Tumbleworm" class="wikilink" title="Tumbleworm">Tumbleworm</a> is in the party, and <a href="Weedsea" class="wikilink" title="Weedsea">Weedsea</a> morphs into <a href="Weedlantis" class="wikilink" title="Weedlantis">Weedlantis</a> if <a href="Shrab" class="wikilink" title="Shrab">Shrab</a> or <a href="Lesmagu" class="wikilink" title="Lesmagu">Lesmagu</a> is.

<a href="Vivipere" class="wikilink" title="Vivipere">Vivipere</a>'s gimmick is that its morphs are all conditional. It morphs into <a href="Vivitron" class="wikilink" title="Vivitron">Vivitron</a> at level 26, which does not sound conditional, except that it morphs into <a href="Vivisource" class="wikilink" title="Vivisource">Vivisource</a> or <a href="Viviteel" class="wikilink" title="Viviteel">Viviteel</a> (depending on gender) at level 24, meaning that it would only morph into Vivitron if it is deliberately stopped from morphing at level 24.

#### Supported but not used yet

The game also supports these conditions, but no tuxemon uses them yet:

- A monster in the party knows a particular technique
- The tuxemon is holding a particular item
- The tuxemon was obtained in a particular way, such as being bred or traded
- The tuxemon itself is currently a particular type
- Random chance
- The party is a certain size, has a certain average level, leans towards a certain type, or includes enough monsters of a certain gender or stage

#### Item morphing

Some morph-causing items are consumed when used; others are not. In <a href="The_Spyder_in_the_Cathedral" class="wikilink" title="The Spyder in the Cathedral">The Spyder in the Cathedral</a>, the default plot, the player is given a choice between five tuxemon - the "<a href="new_releases" class="wikilink" title="new releases">new releases</a>":

- <a href="Dollfin" class="wikilink" title="Dollfin">Dollfin</a>
- <a href="Ignibus" class="wikilink" title="Ignibus">Ignibus</a>
- <a href="Memnomnom" class="wikilink" title="Memnomnom">Memnomnom</a>
- <a href="Budaye" class="wikilink" title="Budaye">Budaye</a>
- <a href="Grintot" class="wikilink" title="Grintot">Grintot</a>

They have a special feature, as does <a href="Botbot" class="wikilink" title="Botbot">Botbot</a>, that they can be made to <a href="morph" class="wikilink" title="morph">morph</a> by exposing them to an item purchased from a Pillar. The morph lasts for one battle, and consumes the item. This means that trainers do get more variety (since there are at least two morph options for each new release tuxemon), but have to keep spending money.

Eventually the protagonist gets access to <a href="Booster_Tech" class="wikilink" title="Booster Tech">Booster Tech</a>, an open source tool that's re-usable and where the morph lasts indefinitely. The Booster Tech can also be used to revert the morph, returning the tuxemon to the previous life stage.

## Evolution methods

Evolution methods and how you can recognize them in the YAML file.

### **standard**

Evolves after reaching a certain level, or any level after that.

Most monsters, if they evolve at all, do so by this method.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "at_level": 24`  
`   }`

### **item**

Evolves after being exposed to a certain item (Morph Items).

This is the second most common method. Monsters that evolve by this method often (but not always) have branching evolutions. For example, <a href="Budaye" class="wikilink" title="Budaye">Budaye</a> morphs into <a href="Bamboon" class="wikilink" title="Bamboon">Bamboon</a> by use of the <a href="Lucky_Bamboo" class="wikilink" title="Lucky Bamboo">Lucky Bamboo</a> item (or <a href="Wood_Booster" class="wikilink" title="Wood Booster">Wood Booster</a>) but into <a href="Frondly" class="wikilink" title="Frondly">Frondly</a> by use of the <a href="Peace_Lily" class="wikilink" title="Peace Lily">Peace Lily</a> item (or <a href="Water_Booster" class="wikilink" title="Water Booster">Water Booster</a>).

`   {`  
`       "monster_slug": "monster_slug",`  
`       "item": {"item_slug": 1.0}`  
`   }`

If one monster has several different morph options, all from the same item, then weight is used to specify what the odds are of one morph over another. For example, <a href="Booster_Tech" class="wikilink" title="Booster Tech">Booster Tech</a> turns <a href="Botbot" class="wikilink" title="Botbot">Botbot</a> into one of five forms. Since all are weight 1.0, there is a 20% chance of each.

### **gender**

Evolves only if it's of a certain gender (e.g. **male**, **female**, **neuter**).

For example, at level 24, <a href="Vivipere" class="wikilink" title="Vivipere">Vivipere</a> morphs into <a href="Viviteel" class="wikilink" title="Viviteel">Viviteel</a> if female and <a href="Vivisource" class="wikilink" title="Vivisource">Vivisource</a> if male.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "gender": "male"`  
`   }`

### **location**

Evolves only if it's inside of a building or outside of it.

For example, <a href="Vivipere" class="wikilink" title="Vivipere">Vivipere</a> morphs into <a href="Vivitrans" class="wikilink" title="Vivitrans">Vivitrans</a> if inside a building.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "inside": true`  
`   }`

### **variables**

Evolves only if the specified game variables match the required values.

For example, <a href="Cackleen" class="wikilink" title="Cackleen">Cackleen</a> morphs into <a href="Brumi" class="wikilink" title="Brumi">Brumi</a> at level 16, if it is night time. <a href="Waysprite" class="wikilink" title="Waysprite">Waysprite</a> morphs into <a href="Angesnow" class="wikilink" title="Angesnow">Angesnow</a> at level 14, if it is day, and <a href="Demosnow" class="wikilink" title="Demosnow">Demosnow</a> if it is night. <a href="Chromeye" class="wikilink" title="Chromeye">Chromeye</a> morphs into one of four options depending on the season (summer, winter, autumn or spring).

`   {`  
`       "monster_slug": "monster_slug",`  
`       "variables": [`  
`           {"key": "daytime", "value": "false"},`  
`           {"key": "season", "value": "summer"}`  
`       ]`  
`   }`

### **stat**

Evolves only if a certain stat comparison is met.

For example, <a href="Katacoon" class="wikilink" title="Katacoon">Katacoon</a> morphs into <a href="Bugnin" class="wikilink" title="Bugnin">Bugnin</a> at level 12 if <a href="Stats" class="wikilink" title="Stats">Dodge</a> is higher than <a href="Stats" class="wikilink" title="Stats">Speed</a>, into <a href="Sumchon" class="wikilink" title="Sumchon">Sumchon</a> if Speed is greater than Dodge, and <a href="Dynastor" class="wikilink" title="Dynastor">Dynastor</a> if both are tied.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "stats": {"stat_type": "speed", "comparison": "greater_than", "target_stat": "dodge"}`  
`   }`

### **tech**

Evolves only if a party member knows a specific technique.

No examples yet.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "tech": "ram"`  
`   }`

### **steps**

Evolves only after walking a certain number of steps.

For example, <a href="Chenipode" class="wikilink" title="Chenipode">Chenipode</a> morphs into <a href="Exapode" class="wikilink" title="Exapode">Exapode</a> after walking 2,500 steps.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "steps": 1000`  
`   }`

### **bond**

Evolves only if the bond value comparison is met.

For example, <a href="Dollfin" class="wikilink" title="Dollfin">Dollfin</a> morphs into <a href="Delfeco" class="wikilink" title="Delfeco">Delfeco</a> at maximum bond of 100. <a href="Sheye" class="wikilink" title="Sheye">Sheye</a> morphs into <a href="Shrab" class="wikilink" title="Shrab">Shrab</a> when bond is 40 or more.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "bond": {"comparison": "equals", "value": 100}`  
`   }`

### **party**

Evolves only if the party meets certain conditions, such as having certain monsters or types in it.

For example, <a href="Duggot" class="wikilink" title="Duggot">Duggot</a> morphs into <a href="Breem" class="wikilink" title="Breem">Breem</a> when <a href="Tumbleworm" class="wikilink" title="Tumbleworm">Tumbleworm</a> is in the party. <a href="Weedsea" class="wikilink" title="Weedsea">Weedsea</a> morphs into <a href="Weedlantis" class="wikilink" title="Weedlantis">Weedlantis</a> if <a href="Shrab" class="wikilink" title="Shrab">Shrab</a> or <a href="Lesmagu" class="wikilink" title="Lesmagu">Lesmagu</a> are in the party.

`   {`  
`       "monster_slug": "monster_slug1",`  
`       "party_conditions": {`  
`           "monster_slugs": {"monster_slug2": 1},`  
`           "monster_types": {"wood": 1}`  
`       }`  
`   }`

The numbers are how many are needed. The other options are `alignment`, `genders`, `party_size`, `party_level` (the party's average level) and `party_stages`.

### **taste_cold**

Evolves only if it has a specific cold taste preference.

No examples yet.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "tastes": {"cold": "mild"}`  
`   }`

### **taste_warm**

Evolves only if it has a specific warm taste preference.

<a href="Claymorior" class="wikilink" title="Claymorior">Claymorior</a> morphs into <a href="Regalance" class="wikilink" title="Regalance">Regalance</a> if it has the Hearty <a href="Taste" class="wikilink" title="Taste">Taste</a>.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "tastes": {"warm": "peppy"}`  
`   }`

### **moves**

Evolves only if certain moves are among the learned ones.

For example, <a href="Vivipere" class="wikilink" title="Vivipere">Vivipere</a> morphs into <a href="Vivicinder" class="wikilink" title="Vivicinder">Vivicinder</a> if it knows <a href="Salamander" class="wikilink" title="Salamander">Salamander</a>.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "moves": ["ram", "dash"]`  
`   }`

### **element**

Evolves only if the monster matches a specific elemental type (for example, because its type was changed by a technique like <a href="Chameleon" class="wikilink" title="Chameleon">Chameleon</a>).

No examples yet.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "element": "fire"`  
`   }`

### **held_item**

Evolves only if the monster is holding a specific item.

No examples yet.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "held_item": "item_slug"`  
`   }`

### **probability**

Evolves only some of the time, when any other conditions are met.

No examples yet.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "probability": 0.5`  
`   }`

### **acquisition**

Evolves only if the monster was obtained in a specific way (e.g. **captured**, **bred**, **gifted**, **traded**).

No examples yet.

`   {`  
`       "monster_slug": "monster_slug",`  
`       "acquisition": "gifted"`  
`   }`
