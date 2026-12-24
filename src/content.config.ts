// Fields for each content type (the wiki's SMW properties). The build checks every page.
import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { glob } from 'astro/loaders';
import { SECTION_KEYS } from './lib/sections';

const list = z.array(z.string()).default([]);
// The CMS saves an empty select as '' and an empty object as null: read both as "not set".
const choice = <T extends readonly [string, ...string[]]>(values: T) =>
  z.preprocess((v) => (v === '' ? null : v), z.enum(values).nullish());
const translations = z.preprocess((v) => v ?? {},
  z.record(z.string(), z.record(z.string(), z.string())));

// Values from Form:Monster. TODO: z.enum once the data is clean.
export const MONSTER_OPTIONS = {
  types: ['Earth', 'Fire', 'Metal', 'Water', 'Wood'],
  sub_elements: ['Earth', 'Fire', 'Frost', 'Heroic', 'Lightning', 'Cosmic', 'Metal', 'Normal',
    'Shadow', 'Sky', 'Venom', 'Water', 'Wood'],
  completed: ['Complete', 'Complete Threat'],
  sexes: ['Male', 'Female', 'Neuter'],
  stages: ['Standalone', 'Basic', 'Stage1', 'Stage2', 'Stage3'],
  terrains: ['Any', 'Boreal/Snow', 'Coastal', 'Desert', 'Extraplanar', 'Extraterrestrial',
    'Freshwater', 'Grassland', 'Jungle', 'Mountains', 'Ruins', 'Sea', 'Swamp', 'Underground',
    'Urban', 'Woodland', 'Other'],
};

// Gameplay fields the wiki copies from the game (tools/import_game_fields.py), under the game's names.
const gameModifiers = z.array(z.record(z.string(), z.any())).nullish();
const gameRecord = z.record(z.string(), z.any()).nullish();
const gameItemFields = {
  sort: z.string().nullish(),
  rarity: z.string().nullish(),
  modifiers: gameModifiers,
  behaviors: gameRecord,
  element_resistances: z.record(z.string(), z.number()).nullish(),
  granted_techniques: z.array(z.string()).nullish(),
  granted_statuses: z.array(z.string()).nullish(),
  max_wear: z.number().nullish(),
  break_chance: z.number().nullish(),
  break_into_item: z.string().nullish(),
  reward_method: z.string().nullish(),
  money_multiplier: z.number().nullish(),
  dynamic_menu: gameRecord,
};

const monsters = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/monsters' }),
  schema: z.object({
    title: z.string(),
    txmn_id: z.number().nullish(),
    species: z.string().nullish(),
    alternative_names: list,
    types: list,
    sub_elements: list,
    completed: list,
    body_shape: list,
    sexes: list,
    stages: list,
    terrains: list,
    blurb: z.string().nullish(),
    height_cm: z.number().nullish(),
    weight_kg: z.number().nullish(),
    catch_rate: z.number().nullish(),   // 0 = can't be caught (the wiki's "TXMN Catch Resistance")
    // The game's lower_catch_resistance and upper_catch_resistance. Each throw picks a number
    // between them and multiplies the capture roll by it: above 1 is easier to catch, below 1 harder.
    catch_resistance: z.object({ lower: z.number(), upper: z.number() }).nullish(),
    tags: list,
    fusion_first: z.string().nullish(),
    fusion_second: z.string().nullish(),
    sources: list,
    source_explanation: z.string().nullish(),
    first_url: z.string().nullish(),
    evolves_from: z.string().nullish(),
    // Other monsters this one is connected to: its counterpart, what it's a fusion of. Only one
    // of the two needs the entry: the other's page shows it too (see connectionsOf).
    connections: z.array(z.object({
      monster: z.string(),                       // the other monster's page id
      connection: z.string(),                    // what this page calls it ("Fusion of")
      reverse_connection: z.string().nullish(),  // what the other's page calls this one ("Fusions"); left out: the same
      inherit_tags: z.boolean().nullish(),       // this monster gets the other's tags (see allMonsters)
    })).default([]),
    // Forms: shinies, colourings, regional forms, sub-species. The page itself is the default
    // form; each form lists only what's different. Its sprites illustrate the form ("delichick_eastern").
    default_form: z.string().nullish(),   // the page's own form's name, when it has forms ("Western")
    forms: z.array(z.object({
      name: z.string(),                   // "Eastern", "Water", "Shiny"
      types: list,                        // when different from the page's
      sub_elements: list,
      description: z.string().nullish(),
      in_game: z.boolean().nullish(),     // false: an idea, not in the game yet
      // Stats, when different from the page's.
      body_shape: list,
      height_cm: z.number().nullish(),
      weight_kg: z.number().nullish(),
      catch_rate: z.number().nullish(),
      // Techniques: learned as well as the page's (the same technique at another level replaces
      // the page's entry), and the page's techniques it doesn't learn.
      techniques: z.array(z.object({
        technique: z.string(),
        level: z.number().nullish(),
        on_evolution: z.boolean().nullish(),
      })).default([]),
      drops_techniques: list,
      // The form of the next stage it evolves into. Left out: the form with the same name, if the
      // next stage has one (Eastern Delichick into Eastern Herotint), else the next stage's default.
      // "default" for the default even when a same-named form exists.
      evolves_into_form: z.string().nullish(),
    })).default([]),
    name_origin: z.string().nullish(),
    design_origin: z.string().nullish(),
    spyder_campaign: z.string().nullish(),
    // One entry per evolution, with the game's condition fields (see tools/evolutions.py).
    evolutions: z.array(z.object({
      to: z.string(),
      at_level: z.number().int().nullish(),
      items: z.array(z.string()).nullish(),
      gender: choice(['male', 'female']),
      time_of_day: choice(['day', 'night']),
      season: choice(['spring', 'summer', 'autumn', 'winter']),
      min_bond: z.number().int().nullish(),
      party_monster: z.string().nullish(),
      party_count: z.number().int().nullish(),
      party_element: z.string().nullish(),
      technique: z.string().nullish(),
      inside: z.boolean().nullish(),
      taste: z.string().nullish(),
      stats: z.object({
        stat: z.string(),
        comparison: z.enum(['greater_than', 'less_than', 'equals']),
        than: z.string(),
      }).nullish(),
      steps: z.number().int().nullish(),
      form: z.string().nullish(),         // only this form evolves this way (a form's name, or the default form's)
      note: z.string().nullish(),
    })).default([]),
    techniques: z.array(z.object({
      technique: z.string(),
      level: z.number().nullish(),
      on_evolution: z.boolean().nullish(),   // learned when it evolves into this monster
    })).default([]),
    // language code -> field -> text; whatever has been contributed.
    translations,
    contributors: list,
    anonymous_edits: z.number().nullish(),
    wiki_title: z.string().nullish(),
    // Migration problems to sort out by hand; delete each once fixed.
    needs_fixing: z.array(z.object({
      issue: z.string(),
      file: z.string().nullish(),
      conflicts_with: z.string().nullish(),
    })).default([]),
    // From the game (tools/import_game_fields.py).
    gender_weights: z.record(z.string(), z.number()).nullish(),
    randomly: z.boolean().nullish(),
    max_moves: z.number().nullish(),
    flairs: z.array(z.string()).nullish(),
    // Wiki template fields the form doesn't define (kept so nothing is lost).
    other_fields: z.record(z.string(), z.string()).default({}),
  }),
});

// A rule as the game writes one: a type and its string parameters (YAML may
// read "3" or 0.5 as numbers; the game keeps them as text).
const rule = {
  type: z.string(),
  parameters: z.array(z.coerce.string()).nullish().transform((v) => v ?? []),
};
// stat_modifiers, as the game's StatModel: step (stages) or value + operation.
const statModifier = z.object({
  step: z.number().int().nullish(),
  value: z.number().nullish(),
  operation: z.preprocess((v) => (v === '' ? null : v), z.string().nullish()),
  max_deviation: z.number().nullish(),
  overridetofull: z.boolean().nullish(),
  max_step_limit: z.number().nullish(),
});
// Effects as the game stores them, in order: [{ type, parameters }].
const effectRules = z.preprocess((v) => v ?? [], z.array(z.object(rule)));
// For a statchange effect (game: stat_modifiers): { armour: { step: 1 } }.
// (The form saves stats left blank as null or all-null objects: dropped.)
const statModifiers = z.preprocess((v) => Object.fromEntries(Object.entries((v ?? {}) as Record<string, any>)
  .filter(([, m]) => m && Object.values(m).some((x) => x != null && x !== ''))),
z.record(z.string(), statModifier));
// When a technique or item can be used, as the game stores it: [{ type, parameters, operator }].
const conditionRules = z.preprocess((v) => v ?? [], z.array(z.object({ ...rule, operator: z.enum(['is', 'not']) })));

// Techniques: Form:Technique / Template:Technique. Accuracy and potency are
// fractions (0.8 = 80%), as in the game's own data. Effects, conditions and
// stat_modifiers are the game's fields (mods/tuxemon/db/technique); see tools/techniques.py.
const techniques = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/techniques' }),
  schema: z.object({
    title: z.string(),
    // Used by the game itself (menus, lost turns, plagues), not learned by monsters:
    // the game's sort "meta". Has a page, but stays out of the technique list.
    internal: z.boolean().nullish(),
    txmn_id: z.number().nullish(),
    blurb: z.string().nullish(),
    completed: list,
    category: list,
    type_1: list,
    type_2: list,
    sub_elements: list,
    family: list,
    speed: z.string().nullish(),
    accuracy: z.number().nullish(),
    power: z.number().nullish(),
    // What it does, in order (game: effects). The conditions it gives its user or
    // target are its `give` effects: [status slug, own_monster / enemy_monster / ...].
    effects: effectRules,
    // When it can be used (game: conditions), e.g. status noddingoff, operator is.
    conditions: conditionRules,
    stat_modifiers: statModifiers,
    // Who it is aimed at (game: target): an area attack is aimed at enemy_team.
    target: z.object({
      enemy_monster: z.boolean().nullish(), enemy_team: z.boolean().nullish(), enemy_trainer: z.boolean().nullish(),
      own_monster: z.boolean().nullish(), own_team: z.boolean().nullish(), own_trainer: z.boolean().nullish(),
    }).nullish(),
    healing_power: z.number().nullish(),
    potency: z.number().nullish(),
    recharge: z.number().nullish(),
    animation_target: z.string().nullish(),
    tags: list,
    sources: list,
    source_explanation: z.string().nullish(),
    translations,
    contributors: list,
    anonymous_edits: z.number().nullish(),
    wiki_title: z.string().nullish(),
    // Migration problems to sort out by hand; delete each once fixed.
    needs_fixing: z.array(z.object({
      issue: z.string(),
      file: z.string().nullish(),
      conflicts_with: z.string().nullish(),
    })).default([]),
    // From the game (tools/import_game_fields.py).
    sort: z.string().nullish(),
    modifiers: gameModifiers,
    behaviors: gameRecord,
    min_recharge: z.number().nullish(),
    initial_delay: z.number().nullish(),
    starting_charge: z.number().nullish(),
    cooldown_multiplier: z.number().nullish(),
    // Wiki template fields the form doesn't define (kept so nothing is lost).
    other_fields: z.record(z.string(), z.string()).default({}),
  }),
});

// Contributors: Form:Contributor. What they made is worked out at build time from
// the Sources of monsters/techniques and the categories on files.
export const CONTRIBUTOR_TYPES = [
  'Contributed to Tuxemon project',
  'Commissioned to create',
  'Released works under a free and open licence',
  'Contributed to a different open source monster taming project',
];
const contributors = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/contributors' }),
  schema: z.object({
    title: z.string(),
    preferred_attribution: z.string().nullish(),
    other_names: list,
    main_website: z.string().nullish(),
    contributor_types: list,
    contributors: list,
    anonymous_edits: z.number().nullish(),
    wiki_title: z.string().nullish(),
    // Migration problems to sort out by hand; delete each once fixed.
    needs_fixing: z.array(z.object({
      issue: z.string(),
      file: z.string().nullish(),
      conflicts_with: z.string().nullish(),
    })).default([]),
    // Wiki template fields the form doesn't define (kept so nothing is lost).
    other_fields: z.record(z.string(), z.string()).default({}),
  }),
});

// Conditions: Form:Condition. Icons are files tagged with the condition's name + size + Main.
const conditions = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/conditions' }),
  schema: z.object({
    title: z.string(),
    txmn_id: z.number().nullish(),
    positive_or_negative: z.string().nullish(),
    response_to_positive_condition: z.string().nullish(),
    response_to_negative_condition: z.string().nullish(),
    response_to_technique_use: z.string().nullish(),
    response_to_item_use: z.string().nullish(),
    response_to_end_of_round: z.string().nullish(),
    replacement_conditions: list,
    text_when_gained: z.string().nullish(),
    end_of_round_text: z.string().nullish(),
    // Shown when the condition does something outside the end of the round,
    // e.g. hurting an attacker or a monster that swaps (NAME is the holder).
    text_when_triggered: z.string().nullish(),
    speed_multiplier: z.number().nullish(),
    melee_multiplier: z.number().nullish(),
    ranged_multiplier: z.number().nullish(),
    armour_multiplier: z.number().nullish(),
    dodge_multiplier: z.number().nullish(),
    // What it does, as the game stores it (mods/tuxemon/db/status): its effects and, for a
    // statchange effect, stat_modifiers. See tools/import_effects.py.
    effects: effectRules,
    stat_modifiers: statModifiers,
    translations,
    contributors: list,
    anonymous_edits: z.number().nullish(),
    wiki_title: z.string().nullish(),
    // Migration problems to sort out by hand; delete each once fixed.
    needs_fixing: z.array(z.object({
      issue: z.string(),
      file: z.string().nullish(),
      conflicts_with: z.string().nullish(),
    })).default([]),
    // From the game (tools/import_game_fields.py).
    sort: z.string().nullish(),
    duration: z.number().nullish(),
    max_stacks: z.number().nullish(),
    step_interval: z.number().nullish(),
    step_effect_type: z.string().nullish(),
    step_effect_value: z.number().nullish(),
    modifiers: gameModifiers,
    behaviors: gameRecord,
    bond: z.any().nullish(),
    // Wiki template fields the form doesn't define (kept so nothing is lost).
    other_fields: z.record(z.string(), z.string()).default({}),
  }),
});

// Items: Form:Item. Images by kind + role: Main Sprite / Art, Main / Alternative.
// Item categories in the order the wiki's item list uses, with its group headings.
export const ITEM_CATEGORIES: [string, string][] = [
  ['Story Item', 'Story Items'],
  ['Functional Item', 'Functional Items'],
  ['Exploration Item', 'Exploration Items'],
  ['Capture Item', 'Capture Items'],
  ['Morph Item', 'Morph Items'],
  ['Held Item', 'Held Items'],
  ['Medicine', 'Medicine'],
  ['Technique Teaching Item', 'Technique Teaching Items'],
  ['Combat Consumable', 'Combat Consumable'],
  ['Out of Combat Consumable', 'Out of Combat Consumable'],
  ['Ingredient Item', 'Ingredients'],
  ['Food Item', 'Food / Dishes'],
  ['Crafting Item', 'Components (aka Ingredients for Tools)'],
  ['Tool Item', 'Tools (Analyzer Devices)'],
  ['No Current Use', 'No Current Use'],
];
const items = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/items' }),
  schema: z.object({
    title: z.string(),
    txmn_id: z.number().nullish(),
    item_category: list,
    // As the game stores them (mods/tuxemon/db/item), see tools/import_effects.py. On a page for
    // several game items, {name} stands for each one's element or technique, as in variant_name.
    effects: effectRules,
    stat_modifiers: statModifiers,
    immunity_to_status: list,             // conditions it protects its holder from (game status slugs)
    // When it can be used (game: conditions), e.g. wild_monster is; base species !threat is.
    conditions: conditionRules,
    // A capture device's rules, as in the game's mods/capture_devices.yaml: specific_capdev_modifier,
    // element / gender / variable modifiers and their fallbacks, random_bounds, capdev_effects...
    capture_device: z.record(z.string(), z.any()).nullish(),
    // Monsters the item comes from or turns into (Petrified Dung and Coproblight, a fossil and its
    // monster). Each monster's page links back to the item.
    monsters: list,
    target: list,
    cost: z.number().nullish(),
    type: z.string().nullish(),
    requirements: z.string().nullish(),
    usable_in: list,
    description: z.string().nullish(),
    consumable: z.boolean().nullish(),
    key_item: z.boolean().nullish(),
    spyder_campaign: z.string().nullish(),
    // One page for a family of game items (a Mantle for each element, a TM for each technique):
    // each variant is one item in the game, with only what differs from the family.
    variant_name: z.string().nullish(),   // how variants are named, "{name}" = the technique or element ("TM: {name}")
    variants: z.array(z.object({
      name: z.string().nullish(),         // when it doesn't follow variant_name
      technique: z.string().nullish(),    // the technique it teaches (slug)
      element: z.string().nullish(),      // the element it's for (type slug)
      stat: z.string().nullish(),         // the stat it's for (armour, dodge, hp, melee, ranged, speed)
      description: z.string().nullish(),  // its in-game description, when it differs from the page's
      sprite: z.string().nullish(),       // which picture on the sprite sheet
      place: z.string().nullish(),        // where it's found or sold (page slug)
      obtain: z.string().nullish(),       // how ("Sold by Scoop vendor")
      cost: z.number().nullish(),
      in_game: z.boolean().nullish(),     // false: planned, not in the game yet
      ...gameItemFields,                  // where the variants differ (tools/import_game_fields.py)
      conditions: conditionRules,         // usable only if, as well as the page's (a TM's tags)
    })).default([]),
    sources: list,
    source_explanation: z.string().nullish(),
    translations,
    contributors: list,
    anonymous_edits: z.number().nullish(),
    wiki_title: z.string().nullish(),
    // Migration problems to sort out by hand; delete each once fixed.
    needs_fixing: z.array(z.object({
      issue: z.string(),
      file: z.string().nullish(),
      conflicts_with: z.string().nullish(),
    })).default([]),
    // From the game (tools/import_game_fields.py).
    ...gameItemFields,
    // Wiki template fields the form doesn't define (kept so nothing is lost).
    other_fields: z.record(z.string(), z.string()).default({}),
  }),
});

// Fields every migrated page type shares.
const common = {
  title: z.string(),
  translations,
  contributors: list,
  anonymous_edits: z.number().nullish(),
  wiki_title: z.string().nullish(),
  needs_fixing: z.array(z.object({
    issue: z.string(),
    file: z.string().nullish(),
    conflicts_with: z.string().nullish(),
  })).default([]),
  other_fields: z.record(z.string(), z.string()).default({}),
};
const credits = { sources: list, source_explanation: z.string().nullish() };
const page = (folder: string, fields: Record<string, z.ZodTypeAny>) => defineCollection({
  loader: glob({ pattern: '**/*.md', base: `./src/content/${folder}` }),
  schema: z.object({ ...common, ...fields }),
});

// Variants: the game's colourings and alternative outfits of a trainer (adventurer_blue). Their sprites
// illustrate the variant (trainer_variants: adventurer_blue); see tools/import_trainer_variants.py.
const trainers = page('trainers', {
  alternative_names: list, genre: list, combat_type: list,
  variants: z.array(z.object({
    name: z.string(),                   // "Blue", "Alt 2 Green"
    description: z.string().nullish(),
    in_game: z.boolean().nullish(),     // false: an idea, not in the game yet
  })).default([]),
  ...credits,
});
const characters = page('characters', { trainer_class: list, first_url: z.string().nullish(), ...credits });
// Types: five-type cycle (generative / overcoming) and the thirteen-element table.
const types = page('types', {
  txmn_id: z.number().nullish(),
  present_in: list,
  generative_type: list,
  overcoming_type: list,
  more_damage_against: list,   // wiki: 13_Weak
  less_damage_against: list,   // wiki: 13_Strong
});
const body_shapes = page('body_shapes', {
  speed_multiplier: z.number().nullish(), hp_multiplier: z.number().nullish(),
  melee_multiplier: z.number().nullish(), ranged_multiplier: z.number().nullish(),
  armour_multiplier: z.number().nullish(), dodge_multiplier: z.number().nullish(),
});
// Island sheets: the islands under the monsters in a battle (the wiki's Template:Environment; in the
// game, gfx/ui/island_sheet/<name>_island_sheet.png). Files: kind Front Island / Back Island, 96px.
const island_sheets = page('island_sheets', { first_url: z.string().nullish(), ...credits });
// for_techniques: listed in the table of technique effects (<x-ask query="effects">), whose
// Details column is the page's text before its "In the game's code" section.
const effects = page('effects', { txmn_id: z.number().nullish(), for_techniques: z.boolean().nullish() });
// Usage conditions: the game's condition types (tuxemon/core/conditions), the rules for when a technique
// or item can be used ("Usable only if"). Not the conditions monsters suffer (Poisoned...), which are `conditions`.
const usage_conditions = page('usage_conditions', {});
// Every other wiki article (Game Bible, guides, lore…): free-form Markdown.
const pages = page('pages', {
  // Where the page sits in the site's topics (src/lib/sections.ts): e.g. world / settlements.
  section: z.enum(SECTION_KEYS).nullish(),
  subsection: z.string().nullish(),
  categories: list,
  old_templates: list,   // templates / #ask queries the old page used, not rebuilt yet
  // This page is the main page of that wiki category (e.g. "Variant").
  category: z.string().nullish(),
  // A place's maps in the game (mods/tuxemon/maps/<name>.tmx): the page shows their wild
  // encounters and shops. Set by tools/import_game_tables.py; correct them here.
  game_maps: list,
});
// Text written on wiki category pages; categories = the categories it sits in (parents).
const category_pages = page('category_pages', {
  categories: list,
  old_templates: list,
});
// Old page names that redirected: where each now leads.
const redirects = defineCollection({
  loader: glob({ pattern: '*.yaml', base: './src/content/redirects' }),
  schema: z.object({
    from: z.string(),
    to: z.string(),
    to_slug: z.string(),
    section: z.string().nullish(),
    generated: z.string().nullish(),   // a page the site makes itself, e.g. "completed/"
  }),
});

// Environments: the game's mods/tuxemon/db/environment/<slug>.yaml, the background and
// islands a battle is fought on. Listed on /environments/ (or <x-ask query="environments">).
// Pictures are files that illustrate the environment, of kind Background (size 256px for the game's current ones, 280px for the wiki's older ones),
// Island 1 (the back island, left half of the game's island sheet)
// or Island 2 (the front island, right half). The file name is the id; it is the game_slug
// unless another page already has that name (desert_environment for "desert").
const environments = defineCollection({
  loader: glob({ pattern: '*.yaml', base: './src/content/environments', generateId: ({ entry }) => entry.replace(/\.yaml$/, '') }),
  schema: z.object({
    title: z.string(),
    game_slug: z.coerce.string(),           // the game's slug, as set_environment takes it
    background: z.string().nullish(),       // the game's file: gfx/ui/combat/…
    island_sheet: z.string().nullish(),     // the game's file: gfx/ui/island_sheet/…
    menu: z.string().nullish(),             // the game's combat menu, when not the usual one (MainParkMenuState)
    unused: z.boolean().nullish(),          // no map in the game sets it
    description: z.string().nullish(),
    needs_fixing: z.array(z.object({
      issue: z.string(),
      file: z.string().nullish(),
      conflicts_with: z.string().nullish(),
    })).default([]),
  }),
});

// One entry per uploaded file: the old File: page (description = licence/credit).
const files = defineCollection({
  // The id is the exact file name, not a slug.
  loader: glob({ pattern: '**/*.yaml', base: './src/content/files', generateId: ({ entry }) => entry.replace(/\.yaml$/, '') }),
  schema: z.object({
    file: z.string(),
    // Pages this file depicts, grouped by type ({ monsters: [...], items: [...] }); read as one list.
    illustrates: z.union([z.record(z.string(), list), list]).nullish()
      .transform((v) => (Array.isArray(v) ? v : Object.values(v ?? {}).flat())),
    role: z.string().nullish(),        // (older exports: a single slot)
    kinds: list,                       // Front Sprite, Art, Call, Song, Game Sound, Interface Art, …; several if it's e.g. Art and a Front Sprite
    sizes: list,                       // 64px, 24px, …
    status: z.enum(['main', 'alternative']).nullish(),
    reverse_of: z.string().nullish(),  // audio: the file this one is played backwards from ("/files/X.ogg"); used as a fainting sound
    sound_effect_slugs: list,          // audio: the game's slugs for this sound (mods/tuxemon/db/sounds), most specific first
    music_slugs: list,                 // songs: the game's slugs for this song (mods/tuxemon/db/music)
    // The game's files made from this one, as paths under mods/tuxemon. "#front" (back, menu01, menu02)
    // names the part of a sheet. tools/check_game_files.py checks them.
    game_files: list,
    based_on: list,                    // files this one was adapted from ("/files/X.gif"), whose authors need credit too
    // A sprite sheet: its grid of frames, each row played as an animation on the file's page.
    // sequence: the frames of a row in the order played, counted from 0 (default: left to right).
    animation: z.object({
      columns: z.number().int().positive().nullish(),   // none: no animation
      rows: z.number().int().positive().nullish(),
      sequence: z.union([z.string(), z.array(z.number().int())]).nullish()
        .transform((v) => (typeof v === 'string' ? v.split(/[\s,]+/).filter(Boolean).map(Number) : v ?? undefined)),
      fps: z.number().positive().nullish(),
    }).nullish(),
    variant: z.boolean().nullish(),    // Category:Variant: shows a variant of the monster (colouring, sub-species, form)
    ai_assisted: z.boolean().nullish(), // made wholly or partly with an AI tool (Category:AI assisted or generated)
    credits: list,                     // contributor names
    credits_in_description: z.boolean().nullish(), // no names here because the description says where they are (e.g. on a poster)
    license: z.string().nullish(),     // CC-BY-SA-3.0 unless the description says otherwise
    license_stated: z.boolean().nullish(), // the source or the description states this licence; unset: the wiki-wide licence applies
    description: z.string().nullish(),
    other_categories: list,            // wiki categories with no field of their own (e.g. projects)
    mime: z.string().nullish(),
    bytes: z.number().nullish(),
    width: z.number().nullish(),
    height: z.number().nullish(),
    uploader: z.string().nullish(),
    uploaded: z.coerce.string().nullish(),
    wiki_name: z.string().nullish(),   // the wiki's name, when saved under another (capitals clash, or renamed to the game's name)
    categories: list,                  // only in details exported before structured fields
  }),
});

// Game tables (tools/import_game_tables.py): one yaml file per entry of the game's
// mods/tuxemon/db/<folder>, with the game's fields as the game has them, so they can be written
// back. game_slug is the game's slug, game_file the file it is in; title and description are
// the wiki's. Encounters and shops also list the maps that use them.
const gameTable = (folder: string, fields: Record<string, z.ZodTypeAny>) => defineCollection({
  loader: glob({ pattern: '*.yaml', base: `./src/content/${folder}`, generateId: ({ entry }) => entry.replace(/\.yaml$/, '') }),
  schema: z.object({
    title: z.string(),
    description: z.string().nullish(),
    game_slug: z.coerce.string(),
    game_file: z.string().nullish(),
    ...fields,
  }).passthrough(),
});
const modifiers = z.array(z.record(z.string(), z.any())).default([]);
const maps = z.array(z.object({ map: z.string(), name: z.string() })).default([]);
const variables = z.array(z.object({ key: z.string(), value: z.coerce.string() })).nullish();
const tastes = gameTable('tastes', { name: z.string().nullish(), taste_type: z.string(), rarity_score: z.number(), modifiers });
const terrains = gameTable('terrains', { name: z.string().nullish(), modifiers });
const weather = gameTable('weather', { name: z.string().nullish(), temperature: z.string().nullish(), wind: z.string().nullish(), modifiers });
const flairs = gameTable('flairs', {
  category: z.string().nullish(), weight: z.number().nullish(), layer: z.number().nullish(), layer_order: z.number().nullish(),
  x_offset: z.number().nullish(), y_offset: z.number().nullish(), sprite_type: z.array(z.string()).nullish(),
  sprite_type_override: z.string().nullish(), color: z.any().nullish(),
});
const encounterMonster = z.object({
  monster: z.string(),
  encounter_rate: z.number(),
  level_range: z.array(z.number()),
  held_items: z.array(z.object({ item_slug: z.string(), probability: z.number() })).default([]),
  variables,
  exp_req_mod: z.number().nullish(),
}).passthrough();
const encounters = gameTable('encounters', {
  encounter_type: z.string().nullish(),
  monsters: z.array(encounterMonster).default([]),
  horde: z.object({ monsters: z.array(encounterMonster).default([]) }).passthrough().nullish(),
  maps,
});
const forSale = z.object({ slug: z.string(), price: z.number(), cost: z.number().nullish(), inventory: z.number().nullish(),
  level: z.number().nullish(), variables, wiki_name: z.string().nullish(), wiki_page: z.string().nullish() }).passthrough();
const shops = gameTable('shops', {
  background: z.string().nullish(),
  resale_multiplier: z.number().nullish(),
  items: z.array(forSale).default([]),
  monsters: z.array(forSale).default([]),
  maps,
});

export const collections = {
  monsters, techniques, contributors, conditions, items,
  trainers, characters, types, body_shapes, island_sheets, effects, usage_conditions,
  environments, pages, category_pages, redirects, files,
  tastes, terrains, weather, flairs, encounters, shops,
};
