mod content_table;

use content_table::{ItemDef, ITEMS};
use std::sync::Arc;
use mod_api::{
    ActiveEffect,
    BlockEntityDrawContext,
    BuildCreativeModeTabContentsEvent,
    ClientHost,
    CubeFace,
    EntityJoinLevelEvent,
    EntityRenderState,
    EntityRenderer,
    Flow,
    GoalSpec,
    Hooks,
    LivingChangeTargetEvent,
    MobCategory,
    MobFilter,
    HostSide,
    Identifier,
    InteractionResult,
    ItemPart,
    ItemStack,
    ItemTooltipEvent,
    ItemsEvent,
    RegisterEntityRenderersEvent,
    RegisterSpecialModelRendererEvent,
    Registrar,
    RegistrationContext,
    ServerHost,
    SpecialModelPart,
    SpecialModelRenderer,
    Tag,
    Text,
    UseItemEvent,
};


// ---------------------------------------------------------------------------
// Entity renderers (original Annoying Villagers skins on box models)
// ---------------------------------------------------------------------------

fn face<'a>(sprite: &'a str, uv: [f32; 4], base: f32) -> CubeFace<'a> {
    let k = 16.0 / base;
    CubeFace::new(sprite).with_uv([uv[0] * k, uv[1] * k, uv[2] * k, uv[3] * k])
}

/// Faces in Direction order: down, up, north (back), south (front), west (right), east (left).
fn box_faces<'a>(
    sprite: &'a str,
    u: f32,
    v: f32,
    w: f32,
    h: f32,
    d: f32,
    base: f32,
) -> [Option<CubeFace<'a>>; 6] {
    let f = |a: f32, b: f32, c: f32, e: f32| Some(face(sprite, [a, b, c, e], base));
    [
        f(u + d + w, v, u + d + 2.0 * w, v + d),
        f(u + d, v, u + d + w, v + d),
        f(u + d + w + d, v + d, u + d + 2.0 * w + d, v + d + h),
        f(u + d, v + d, u + d + w, v + d + h),
        f(u, v + d, u + d, v + d + h),
        f(u + d + w, v + d, u + d + w + d, v + d + h),
    ]
}

fn draw_cube(
    draw: &mut dyn BlockEntityDrawContext,
    sprite: &str,
    tint: u32,
    from: [f32; 3],
    to: [f32; 3],
    u: f32,
    v: f32,
    w: f32,
    h: f32,
    d: f32,
) {
    draw.cube(from, to, box_faces(sprite, u, v, w, h, d, 64.0), tint);
}

/// Faithful box geometry of the original AnnoyingLib `ModelRig` used by
/// Steve/Alex/Chris/knight/scout/etc. The old version used a vanilla player
/// layout, but these skins use a split-limb UV layout (left arm 32,48; left leg
/// 16,48; split shoulders/hands and knees). Rebuilding the exact pieces fixes
/// the missing / mangled body parts on every non-villager NPC.
struct RigRenderer {
    sprite: String,
    dead_sprite: Option<String>,
    slim: bool,
}

impl EntityRenderer for RigRenderer {
    fn submit(
        &self,
        entity: &EntityRenderState,
        draw: &mut dyn BlockEntityDrawContext,
    ) -> Result<(), String> {
        let living = entity.living;
        let dead = living.is_some_and(|l| l.death_time > 0.0);
        let sprite = if dead {
            self.dead_sprite.as_deref().unwrap_or(&self.sprite)
        } else {
            self.sprite.as_str()
        };
        let turn = living.map_or(entity.yaw, |l| l.body_rot);
        draw.rotate_about([0.0, 1.0, 0.0], -turn, [0.0; 3]);
        if dead {
            if let Some(l) = living {
                let tip = (l.death_time / 20.0).min(1.0) * 90.0;
                draw.rotate_about([0.0, 0.0, 1.0], tip, [0.0; 3]);
            }
        }
        let scale = 0.9375 * living.map_or(1.0, |l| l.scale);
        draw.scale([scale, scale, scale]);
        let tint = if living.is_some_and(|l| l.has_red_overlay) {
            0xFF8080
        } else {
            0xFFFFFF
        };
        let (walk_pos, walk_speed, head_yaw, head_pitch) = living.map_or(
            (0.0, 0.0, 0.0, 0.0),
            |l| (l.walk_animation_pos, l.walk_animation_speed, l.y_rot, l.x_rot),
        );
        let phase = walk_pos * 0.6662;
        let swing = phase.sin() * 1.4 * walk_speed * 57.29578;

        // ---- split legs: upper (7) + lower (6), exact ModelRig UVs ----
        let leg_bend_r = (-swing).max(0.0) * 0.55;
        let leg_bend_l = (swing).max(0.0) * 0.55;
        for (pivot_x, upper_u, upper_v, over_u, over_v, lower_u, lower_v, low_over_u, low_over_v, upper_swing, knee) in [
            (-1.9_f32, 0.0_f32, 16.0_f32, 0.0_f32, 32.0_f32, 0.0_f32, 22.0_f32, 0.0_f32, 38.0_f32, swing, leg_bend_r),
            (1.9_f32, 16.0_f32, 48.0_f32, 0.0_f32, 48.0_f32, 16.0_f32, 54.0_f32, 0.0_f32, 54.0_f32, -swing, leg_bend_l),
        ] {
            draw.push();
            draw.translate([pivot_x / 16.0, 12.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], upper_swing, [0.0; 3]);
            draw_cube(draw, sprite, tint, [-2.0, -7.0, -2.0], [2.0, 0.0, 2.0], upper_u, upper_v, 4.0, 7.0, 4.0);
            if !dead {
                draw_cube(draw, sprite, tint, [-2.25, -6.25, -2.25], [2.25, 0.25, 2.25], over_u, over_v, 4.0, 6.0, 4.0);
            }
            draw.translate([0.0, -6.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], knee, [0.0; 3]);
            draw_cube(draw, sprite, tint, [-2.0, -6.0, -2.0], [2.0, 0.0, 2.0], lower_u, lower_v, 4.0, 6.0, 4.0);
            if !dead {
                draw_cube(draw, sprite, tint, [-2.25, -6.25, -2.25], [2.25, 0.25, 2.25], low_over_u, low_over_v, 4.0, 6.0, 4.0);
            }
            draw.pop();
        }

        // ---- torso + outer clothing layer ----
        draw_cube(draw, sprite, tint, [-4.0, 12.0, -2.0], [4.0, 24.0, 2.0], 16.0, 16.0, 8.0, 12.0, 4.0);
        if !dead {
            draw_cube(draw, sprite, tint, [-4.25, 11.75, -2.25], [4.25, 24.25, 2.25], 16.0, 32.0, 8.0, 12.0, 4.0);
        }

        // ---- split arms: upper (7) + hand (6), pivots at x=+-5, y=22, exact UVs ----
        let arm_w = if self.slim { 3.0_f32 } else { 4.0_f32 };
        let r_min_x = if self.slim { -2.0_f32 } else { -3.0_f32 };
        let l_min_x = -1.0_f32;
        for (pivot_x, min_x, upper_u, upper_v, over_u, over_v, hand_u, hand_v, hand_over_u, hand_over_v, arm_swing, elbow) in [
            (-5.0_f32, r_min_x, 40.0_f32, 16.0_f32, 40.0_f32, 32.0_f32, 40.0_f32, 22.0_f32, 40.0_f32, 38.0_f32, -swing, -swing * 0.25),
            (5.0_f32, l_min_x, 32.0_f32, 48.0_f32, 48.0_f32, 48.0_f32, 32.0_f32, 54.0_f32, 48.0_f32, 54.0_f32, swing, swing * 0.25),
        ] {
            draw.push();
            draw.translate([pivot_x / 16.0, 22.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], arm_swing, [0.0; 3]);
            draw_cube(draw, sprite, tint, [min_x, -5.0, -2.0], [min_x + arm_w, 2.0, 2.0], upper_u, upper_v, arm_w, 7.0, 4.0);
            if !dead {
                draw_cube(draw, sprite, tint, [min_x - 0.25, -4.25, -2.25], [min_x + arm_w + 0.25, 2.25, 2.25], over_u, over_v, arm_w, 6.0, 4.0);
            }
            draw.translate([0.0, -4.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], elbow, [0.0; 3]);
            draw_cube(draw, sprite, tint, [min_x, -6.0, -2.0], [min_x + arm_w, 0.0, 2.0], hand_u, hand_v, arm_w, 6.0, 4.0);
            if !dead {
                draw_cube(draw, sprite, tint, [min_x - 0.25, -6.25, -2.25], [min_x + arm_w + 0.25, 0.25, 2.25], hand_over_u, hand_over_v, arm_w, 6.0, 4.0);
            }
            draw.pop();
        }

        // ---- head + hat layer ----
        draw.push();
        draw.translate([0.0, 24.0 / 16.0, 0.0]);
        draw.rotate_about([0.0, 1.0, 0.0], -head_yaw, [0.0; 3]);
        draw.rotate_about([1.0, 0.0, 0.0], head_pitch, [0.0; 3]);
        draw_cube(draw, sprite, tint, [-4.0, 0.0, -4.0], [4.0, 8.0, 4.0], 0.0, 0.0, 8.0, 8.0, 8.0);
        if !dead {
            draw_cube(draw, sprite, tint, [-4.5, -0.5, -4.5], [4.5, 8.5, 4.5], 32.0, 0.0, 8.0, 8.0, 8.0);
        }
        draw.pop();
        Ok(())
    }
}

/// Faithful `ModelRigVillager` used by Jev: 10-texel villager head with nose
/// and hat, 6-deep body, long robe, split arms at UV (40,46)/(40,52) and split
/// legs. The previous player-shaped model sampled the wrong texture regions
/// (and had 8x8 player head), which is why Jev appeared as mangled remains.
struct JevRenderer {
    sprite: String,
    dead_sprite: Option<String>,
}

impl EntityRenderer for JevRenderer {
    fn submit(
        &self,
        entity: &EntityRenderState,
        draw: &mut dyn BlockEntityDrawContext,
    ) -> Result<(), String> {
        let living = entity.living;
        let dead = living.is_some_and(|l| l.death_time > 0.0);
        let sprite = if dead {
            self.dead_sprite.as_deref().unwrap_or(&self.sprite)
        } else {
            self.sprite.as_str()
        };
        let turn = living.map_or(entity.yaw, |l| l.body_rot);
        draw.rotate_about([0.0, 1.0, 0.0], -turn, [0.0; 3]);
        if dead {
            if let Some(l) = living {
                let tip = (l.death_time / 20.0).min(1.0) * 90.0;
                draw.rotate_about([0.0, 0.0, 1.0], tip, [0.0; 3]);
            }
        }
        let scale = 0.9375 * living.map_or(1.0, |l| l.scale);
        draw.scale([scale, scale, scale]);
        let tint = if living.is_some_and(|l| l.has_red_overlay) {
            0xFF8080
        } else {
            0xFFFFFF
        };
        let (walk_pos, walk_speed, head_yaw, head_pitch) = living.map_or(
            (0.0, 0.0, 0.0, 0.0),
            |l| (l.walk_animation_pos, l.walk_animation_speed, l.y_rot, l.x_rot),
        );
        let phase = walk_pos * 0.6662;
        let swing = phase.sin() * 1.4 * walk_speed * 57.29578;

        // Split legs: pivots at x=+-2, y=12; upper 7, lower 6.
        let leg_bend_r = (-swing).max(0.0) * 0.55;
        let leg_bend_l = (swing).max(0.0) * 0.55;
        for (pivot_x, upper_swing, knee) in [(-2.0_f32, swing, leg_bend_r), (2.0_f32, -swing, leg_bend_l)] {
            draw.push();
            draw.translate([pivot_x / 16.0, 12.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], upper_swing, [0.0; 3]);
            draw_cube(draw, sprite, tint, [-2.0, -7.0, -2.0], [2.0, 0.0, 2.0], 0.0, 22.0, 4.0, 7.0, 4.0);
            draw.translate([0.0, -6.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], knee, [0.0; 3]);
            draw_cube(draw, sprite, tint, [-2.0, -6.0, -2.0], [2.0, 0.0, 2.0], 0.0, 28.0, 4.0, 6.0, 4.0);
            draw.pop();
        }

        // Body (8x12x6) and long robe layer (8x20x6).
        draw_cube(draw, sprite, tint, [-4.0, 12.0, -3.0], [4.0, 24.0, 3.0], 16.0, 20.0, 8.0, 12.0, 6.0);
        if !dead {
            draw_cube(draw, sprite, tint, [-4.25, 3.75, -3.25], [4.25, 24.25, 3.25], 0.0, 38.0, 8.0, 20.0, 6.0);
        }

        // Split arms with the villager model UVs (40,46) upper / (40,52) hand.
        for (pivot_x, min_x, arm_swing, elbow) in [(-5.0_f32, -3.0_f32, -swing, -swing * 0.25), (5.0_f32, -1.0_f32, swing, swing * 0.25)] {
            draw.push();
            draw.translate([pivot_x / 16.0, 22.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], arm_swing, [0.0; 3]);
            draw_cube(draw, sprite, tint, [min_x, -5.0, -2.0], [min_x + 4.0, 2.0, 2.0], 40.0, 46.0, 4.0, 7.0, 4.0);
            draw.translate([0.0, -4.0 / 16.0, 0.0]);
            draw.rotate_about([1.0, 0.0, 0.0], elbow, [0.0; 3]);
            draw_cube(draw, sprite, tint, [min_x, -6.0, -2.0], [min_x + 4.0, 0.0, 2.0], 40.0, 52.0, 4.0, 6.0, 4.0);
            draw.pop();
        }

        // Villager head (8x10x8), nose and inflated hat.
        draw.push();
        draw.translate([0.0, 24.0 / 16.0, 0.0]);
        draw.rotate_about([0.0, 1.0, 0.0], -head_yaw, [0.0; 3]);
        draw.rotate_about([1.0, 0.0, 0.0], head_pitch, [0.0; 3]);
        draw_cube(draw, sprite, tint, [-4.0, 0.0, -4.0], [4.0, 10.0, 4.0], 0.0, 0.0, 8.0, 10.0, 8.0);
        draw_cube(draw, sprite, tint, [-1.0, -1.0, 4.0], [1.0, 3.0, 6.0], 24.0, 0.0, 2.0, 4.0, 2.0);
        if !dead {
            draw_cube(draw, sprite, tint, [-4.45, -2.45, -4.45], [4.45, 10.45, 4.45], 32.0, 0.0, 8.0, 12.0, 8.0);
        }
        draw.pop();
        Ok(())
    }
}

struct MobVisual {
    id: &'static str,
    sprite: &'static str,
    dead: Option<&'static str>,
    kind: u8, // 0 = RigRenderer, 1 = Jev villager rig, 2 = golem
}

const MOB_VISUALS: &[MobVisual] = &[
    MobVisual { id: "blue_demon", sprite: "annoyingvillagers:entity/blue_demon", dead: None, kind: 0 },
    MobVisual { id: "villager_scout", sprite: "annoyingvillagers:entity/villager_scout", dead: Some("annoyingvillagers:entity/villager_scout_dead"), kind: 0 },
    MobVisual { id: "villager_scout_captain", sprite: "annoyingvillagers:entity/villager_scout", dead: Some("annoyingvillagers:entity/villager_scout_dead"), kind: 0 },
    MobVisual { id: "blue_villager_knight", sprite: "annoyingvillagers:entity/blue_villager_knight", dead: Some("annoyingvillagers:entity/blue_villager_knight_dead"), kind: 0 },
    MobVisual { id: "green_villager_knight", sprite: "annoyingvillagers:entity/green_villager_knight", dead: Some("annoyingvillagers:entity/green_villager_knight_dead"), kind: 0 },
    MobVisual { id: "red_villager_knight", sprite: "annoyingvillagers:entity/red_villager_knight", dead: Some("annoyingvillagers:entity/red_villager_knight_dead"), kind: 0 },
    MobVisual { id: "purple_villager_knight", sprite: "annoyingvillagers:entity/purple_villager_knight", dead: Some("annoyingvillagers:entity/purple_villager_knight_dead"), kind: 0 },
    MobVisual { id: "steve", sprite: "annoyingvillagers:entity/steve", dead: Some("annoyingvillagers:entity/steve_dead"), kind: 0 },
    MobVisual { id: "angry_steve", sprite: "annoyingvillagers:entity/angry_steve", dead: Some("annoyingvillagers:entity/steve_dead"), kind: 0 },
    MobVisual { id: "alex", sprite: "annoyingvillagers:entity/alex", dead: Some("annoyingvillagers:entity/alex_dead"), kind: 0 },
    MobVisual { id: "chris", sprite: "annoyingvillagers:entity/chris", dead: Some("annoyingvillagers:entity/chris_dead"), kind: 0 },
    MobVisual { id: "jev", sprite: "annoyingvillagers:entity/jev", dead: Some("annoyingvillagers:entity/jev_dead"), kind: 1 },
];

// ---------------------------------------------------------------------------
// Component helpers
// ---------------------------------------------------------------------------

enum C {
    Double(f64),
    Str(&'static str),
    List(Vec<C>),
    Obj(Vec<(&'static str, C)>),
}

fn tag_of(c: C) -> Tag {
    match c {
        C::Double(v) => Tag::Double(v.to_bits()),
        C::Str(s) => Tag::String(s.into()),
        C::List(items) => Tag::List(items.into_iter().map(tag_of).collect()),
        C::Obj(entries) => {
            Tag::compound(entries.into_iter().map(|(k, v)| (k, tag_of(v))).collect::<Vec<_>>())
        }
    }
}

fn weapon_attributes(damage: f64, speed: f64) -> Tag {
    tag_of(C::List(vec![
        C::Obj(vec![
            ("type", C::Str("minecraft:attack_damage")),
            ("id", C::Str("minecraft:base_attack_damage")),
            ("amount", C::Double(damage)),
            ("operation", C::Str("add_value")),
            ("slot", C::Str("mainhand")),
        ]),
        C::Obj(vec![
            ("type", C::Str("minecraft:attack_speed")),
            ("id", C::Str("minecraft:base_attack_speed")),
            ("amount", C::Double(speed)),
            ("operation", C::Str("add_value")),
            ("slot", C::Str("mainhand")),
        ]),
    ]))
}

fn armor_attributes(armor: f64, toughness: f64) -> Tag {
    tag_of(C::List(vec![
        C::Obj(vec![
            ("type", C::Str("minecraft:armor")),
            ("id", C::Str("minecraft:base_armor")),
            ("amount", C::Double(armor)),
            ("operation", C::Str("add_value")),
            ("slot", C::Str("armor")),
        ]),
        C::Obj(vec![
            ("type", C::Str("minecraft:armor_toughness")),
            ("id", C::Str("minecraft:base_armor_toughness")),
            ("amount", C::Double(toughness)),
            ("operation", C::Str("add_value")),
            ("slot", C::Str("armor")),
        ]),
    ]))
}

fn equippable(slot: &str, asset: &str) -> Tag {
    let asset_id = format!("annoyingvillagers:{asset}");
    Tag::compound(vec![
        ("slot", Tag::String(slot.into())),
        ("asset_id", Tag::String(asset_id.as_str().into())),
        ("equip_sound", Tag::String("minecraft:item.armor.equip_diamond".into())),
    ])
}

const fn col(r: u32, g: u32, b: u32) -> u32 {
    0xFF00_0000 | (r << 16) | (g << 8) | b
}

const C_GOLD: u32 = col(255, 200, 96);
const C_AQUA: u32 = col(112, 224, 255);
const C_TEXT: u32 = col(196, 204, 214);
const C_GREEN: u32 = col(132, 238, 148);

fn find_def(id: &str) -> Option<&'static ItemDef> {
    let short = id.strip_prefix("annoyingvillagers:").unwrap_or(id);
    ITEMS.iter().find(|d| d.id == short)
}

// ---------------------------------------------------------------------------
// Right-click abilities
// ---------------------------------------------------------------------------

struct AbilityPart {
    ability: &'static str,
    zh: &'static str,
    cooldown: i32,
}

fn apply_buffs(
    host: &mut dyn ServerHost,
    player: mod_api::PlayerRef,
    effects: &[(&str, i32, i32)],
) -> usize {
    let mut applied = 0usize;
    for &(name, seconds, amplifier) in effects {
        let Some(key) = host.effect_key(name) else {
            continue;
        };
        let effect = ActiveEffect::new(key, seconds * 20, amplifier, false, true, true);
        if let Some(living) = host.living(player.entity()) {
            if living.add_effect(host, &effect) {
                applied += 1;
            }
        }
    }
    applied
}

fn ability_cooldown(ability: &str) -> i32 {
    match ability {
        "legendary" | "great" | "holy_llama" => 600,
        "darkness" | "trident" => 500,
        "woopie" | "red_steel" | "ruby" => 400,
        "black_fire" | "blue_flame" | "thunder" => 300,
        "destruction_eye" => 600,
        "enchant_bed" => 1200,
        _ => 20,
    }
}

#[mod_api::horizon_part]
impl ItemPart for AbilityPart {
    fn use_item(
        &self,
        host: HostSide<'_>,
        event: &mut UseItemEvent<'_>,
    ) -> Option<InteractionResult> {
        match host {
            HostSide::Client(_) => Some(InteractionResult::Success),
            HostSide::Server(host) => {
                let Some(player) = host.player(event.player) else {
                    return None;
                };
                let item_id = event.stack.item().id(host);
                if player.has_item_cooldown(host, item_id.as_str()).unwrap_or(false) {
                    let pct = player
                        .item_cooldown_percent(host, item_id.as_str())
                        .unwrap_or(1.0);
                    let secs = ((self.cooldown as f32 * pct) / 20.0).ceil() as i32;
                    let _ = player.action_bar(
                        host,
                        Text::literal(format!("{} 冷却中：约 {} 秒", self.zh, secs.max(1))),
                    );
                    return Some(InteractionResult::SuccessServer);
                }

                let message: String;
                match self.ability {
                    "legendary" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:strength", 10, 1),
                                ("minecraft:speed", 10, 0),
                                ("minecraft:resistance", 10, 0),
                            ],
                        );
                        message = "传奇之剑觉醒：力量 II · 速度 I · 抗性提升 I（10 秒）".into();
                    }
                    "darkness" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:strength", 8, 1),
                                ("minecraft:speed", 8, 0),
                            ],
                        );
                        message = "黑暗之力涌动：力量 II · 速度 I（8 秒）".into();
                    }
                    "great" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:strength", 8, 2),
                                ("minecraft:slowness", 8, 0),
                                ("minecraft:resistance", 8, 0),
                            ],
                        );
                        message = "巨剑蓄力：力量 III · 抗性提升 I（8 秒）".into();
                    }
                    "woopie" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:jump_boost", 10, 2),
                                ("minecraft:slow_falling", 10, 0),
                                ("minecraft:speed", 10, 0),
                            ],
                        );
                        message = "Woopie：跳跃提升 III · 缓降 · 速度 I（10 秒）".into();
                    }
                    "trident" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:conduit_power", 15, 0),
                                ("minecraft:dolphins_grace", 15, 0),
                                ("minecraft:water_breathing", 15, 0),
                            ],
                        );
                        message = "蓝魔三叉戟：潮涌能量 · 海豚的恩惠 · 水下呼吸（15 秒）".into();
                    }
                    "red_steel" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:strength", 8, 1),
                                ("minecraft:fire_resistance", 8, 0),
                            ],
                        );
                        message = "红钢之力：力量 II · 防火（8 秒）".into();
                    }
                    "black_fire" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:fire_resistance", 8, 0),
                                ("minecraft:strength", 8, 0),
                            ],
                        );
                        message = "黑火护体：防火 · 力量 I（8 秒）".into();
                    }
                    "blue_flame" => {
                        apply_buffs(host, player, &[("minecraft:speed", 8, 1)]);
                        message = "蓝色烈焰：速度 II（8 秒）".into();
                    }
                    "holy_llama" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:absorption", 10, 2),
                                ("minecraft:resistance", 10, 1),
                            ],
                        );
                        message = "圣来电锤：伤害吸收 III · 抗性提升 II（10 秒）".into();
                    }
                    "ruby" => {
                        apply_buffs(host, player, &[("minecraft:regeneration", 5, 0)]);
                        message = "红宝石光辉：生命恢复 I（5 秒）".into();
                    }
                    "thunder" => {
                        apply_buffs(host, player, &[("minecraft:speed", 5, 2)]);
                        message = "雷霆加身：速度 III（5 秒）".into();
                    }
                    "destruction_eye" => {
                        apply_buffs(
                            host,
                            player,
                            &[
                                ("minecraft:strength", 10, 1),
                                ("minecraft:absorption", 10, 2),
                                ("minecraft:speed", 10, 1),
                            ],
                        );
                        message = "毁灭之眼苏醒：力量 II · 伤害吸收 III · 速度 II（10 秒）".into();
                    }
                    "enchant_bed" => {
                        apply_buffs(host, player, &[("minecraft:regeneration", 5, 0)]);
                        message = "附魔床的暖意：生命恢复 I（5 秒）".into();
                    }
                    "jev_book" => {
                        let _ = player.tell(host, Text::literal("══ 杰夫的书 · Annoying Villagers ══"));
                        let _ = player.tell(
                            host,
                            Text::literal("· 村民们并不总是温顺，传说武器散落在他们手中。"),
                        );
                        let _ = player.tell(
                            host,
                            Text::literal("· 收集压缩钻石、暗黑下界合金与宝石，锻造属于自己的装备。"),
                        );
                        let _ = player.tell(
                            host,
                            Text::literal("· 生物与刷怪蛋将在后续版本加入，本版本先开放全部物品。"),
                        );
                        message = "你翻开了杰夫的书。".into();
                    }
                    "hook_gun" => {
                        message = "钩枪：抓钩发射功能将在后续版本加入（当前为物品展示）。".into();
                    }
                    "villager_head" => {
                        message = "村民头套：戴在头上可以伪装成村民（生物交互后续加入）。".into();
                    }
                    _ => {
                        message = format!("{}：没有特殊效果。", self.zh);
                    }
                }

                let _ = player.action_bar(host, Text::literal(message));
                if self.cooldown > 0 {
                    let _ = player.set_item_cooldown(host, item_id.as_str(), self.cooldown);
                }
                Some(InteractionResult::SuccessServer)
            }
        }
    }
}

struct Item3dRenderer;

impl SpecialModelRenderer for Item3dRenderer {
    fn extract(
        &self,
        host: &dyn ClientHost,
        stack: &ItemStack,
        _config: &Tag,
    ) -> Result<Vec<SpecialModelPart>, String> {
        let id = stack.item().id(host);
        let short = id.strip_prefix("annoyingvillagers:").unwrap_or(id.as_str());
        Ok(vec![SpecialModelPart::new(format!(
            "annoyingvillagers:item/{}_3d",
            short
        ))])
    }
}


// ---------------------------------------------------------------------------
// Faction rules (original Annoying Villagers teams)
// ---------------------------------------------------------------------------

#[derive(Clone, Copy, PartialEq, Eq)]
enum Faction {
    Hero,
    Villagers,
    Golem,
    BlueDemon,
    AngrySteve,
}

fn faction_of(kind: &str) -> Option<Faction> {
    let short = kind.strip_prefix("annoyingvillagers:").unwrap_or(kind);
    match short {
        "steve" | "alex" | "chris" | "jev" => Some(Faction::Hero),
        "villager_scout"
        | "villager_scout_captain"
        | "blue_villager_knight"
        | "green_villager_knight"
        | "red_villager_knight"
        | "purple_villager_knight" => Some(Faction::Villagers),
        "iron_golem_warrior" => Some(Faction::Golem),
        "blue_demon" => Some(Faction::BlueDemon),
        "angry_steve" => Some(Faction::AngrySteve),
        _ => None,
    }
}

fn can_target(attacker: Faction, target: Option<Faction>, target_is_player: bool, target_is_vanilla_monster: bool) -> bool {
    match attacker {
        // 主角团：与玩家友好；敌对村民王国、蓝魔、狂暴 Steve 和原版怪物。
        Faction::Hero => match target {
            Some(Faction::Villagers | Faction::Golem | Faction::BlueDemon | Faction::AngrySteve) => true,
            Some(_) => false,
            None => !target_is_player && target_is_vanilla_monster,
        },
        // 村民王国：敌视玩家、主角团、蓝魔、狂暴 Steve 和原版怪物；不攻击同胞与铁傀儡。
        Faction::Villagers => match target {
            Some(Faction::Hero | Faction::BlueDemon | Faction::AngrySteve) => true,
            Some(_) => false,
            None => target_is_player || target_is_vanilla_monster,
        },
        // 铁傀儡战士：保护村民王国；攻击主角团、蓝魔、狂暴 Steve 和原版怪物；不主动打玩家。
        Faction::Golem => match target {
            Some(Faction::Hero | Faction::BlueDemon | Faction::AngrySteve) => true,
            Some(_) => false,
            None => !target_is_player && target_is_vanilla_monster,
        },
        // 蓝魔：与所有其他阵营、玩家和原版怪物敌对。
        Faction::BlueDemon => match target {
            Some(Faction::BlueDemon) => false,
            Some(_) => true,
            None => target_is_player || target_is_vanilla_monster,
        },
        // 狂暴 Steve：除自己外，攻击玩家、所有阵营和原版怪物。
        Faction::AngrySteve => match target {
            Some(Faction::AngrySteve) => false,
            Some(_) => true,
            None => target_is_player || target_is_vanilla_monster,
        },
    }
}

fn spawn_egg_faction(id: &str) -> Option<(&'static str, &'static str)> {
    let short = id.strip_prefix("annoyingvillagers:")?;
    let mob = short.strip_suffix("_spawn_egg")?;
    match mob {
        "steve" | "chris" => Some((
            "史蒂夫小队",
            "与玩家、艾历克斯小队友好；敌对村民王国、蓝魔、狂暴 Steve 和怪物。",
        )),
        "alex" | "jev" => Some((
            "艾历克斯小队",
            "与玩家、史蒂夫小队友好；敌对村民王国、蓝魔、狂暴 Steve 和怪物。",
        )),
        "villager_scout" | "villager_scout_captain" | "blue_villager_knight"
        | "green_villager_knight" | "red_villager_knight" | "purple_villager_knight" => Some((
            "村民王国",
            "敌对玩家、主角团、蓝魔、狂暴 Steve 和怪物；与铁傀儡战士同阵营。",
        )),
        "iron_golem_warrior" => Some((
            "村民王国守卫",
            "保护村民王国，攻击主角团、蓝魔、狂暴 Steve 和怪物；不主动攻击玩家。",
        )),
        "blue_demon" => Some((
            "蓝魔阵营",
            "敌对玩家、主角团、村民王国、狂暴 Steve 和怪物。",
        )),
        "angry_steve" => Some((
            "狂暴阵营",
            "与玩家及所有其他阵营为敌。",
        )),
        _ => None,
    }
}

// ---------------------------------------------------------------------------
// The mod
// ---------------------------------------------------------------------------

#[derive(Default)]
struct AnnoyingVillagers;

#[mod_api::horizon_mod]
impl Hooks for AnnoyingVillagers {
    fn register(&self, r: &mut dyn Registrar, _cx: &RegistrationContext) {
        for def in ITEMS {
            let Some(ability) = def.ability else {
                continue;
            };
            // Fishing rods keep their vanilla fishing behaviour.
            if ability == "fishing" {
                continue;
            }
            let id = format!("annoyingvillagers:{}", def.id);
            let key = r.item_key(&id);
            r.item_part(
                key,
                AbilityPart {
                    ability,
                    zh: def.zh,
                    cooldown: ability_cooldown(ability),
                },
            );
        }
    }

    fn items(&self, _context: &RegistrationContext, event: &mut ItemsEvent<'_>) {
        for def in ITEMS {
            let mut item = mod_api::Item::new(
                format!("annoyingvillagers:{}", def.id),
                def.template,
            );
            item.max_stack_size = Some(def.max_stack);

            if let Some(max_damage) = def.max_damage {
                item.components.push((
                    "minecraft:max_damage".to_owned(),
                    Some(Tag::Int(max_damage)),
                ));
            }
            if let Some(attack) = def.attack {
                item.components.push((
                    "minecraft:attribute_modifiers".to_owned(),
                    Some(weapon_attributes(attack, def.speed.unwrap_or(-2.4))),
                ));
            }
            if let Some(armor) = def.armor {
                item.components.push((
                    "minecraft:attribute_modifiers".to_owned(),
                    Some(armor_attributes(armor, def.toughness.unwrap_or(0.0))),
                ));
            }
            if let (Some(slot), Some(asset)) = (def.slot, def.asset) {
                item.components.push((
                    "minecraft:equippable".to_owned(),
                    Some(equippable(slot, asset)),
                ));
            }
            event.items.push(item);
        }
    }

    fn build_creative_mode_tab_contents(
        &self,
        host: &mut dyn ClientHost,
        event: &mut BuildCreativeModeTabContentsEvent<'_>,
    ) {
        if !matches!(
            event.tab,
            "minecraft:combat"
                | "minecraft:tools"
                | "minecraft:ingredients"
                | "minecraft:spawn_eggs"
        ) {
            return;
        }
        for def in ITEMS {
            let target = match def.cat {
                "武器" | "盾牌" | "护甲" => "minecraft:combat",
                "工具" => "minecraft:tools",
                "生物蛋" => "minecraft:spawn_eggs",
                _ => "minecraft:ingredients",
            };
            if target != event.tab {
                continue;
            }
            let Ok(ident) = Identifier::parse(&format!("annoyingvillagers:{}", def.id)) else {
                continue;
            };
            let Some(key) = host.item_key(&ident) else {
                continue;
            };
            if let Some(stack) = ItemStack::new(key, 1) {
                event.items.push(stack);
            }
        }
    }

    fn register_special_model_renderer(
        &self,
        _context: &RegistrationContext,
        event: &mut RegisterSpecialModelRendererEvent<'_>,
    ) {
        event.renderers.register(
            "annoyingvillagers:item3d".to_owned(),
            Arc::new(Item3dRenderer),
        );
    }

    fn register_entity_renderers(
        &self,
        _context: &RegistrationContext,
        event: &mut RegisterEntityRenderersEvent<'_>,
    ) {
        for mob in MOB_VISUALS {
            let renderer: Arc<dyn EntityRenderer> = match mob.kind {
                1 => Arc::new(JevRenderer {
                    sprite: mob.sprite.to_owned(),
                    dead_sprite: mob.dead.map(str::to_owned),
                }),
                _ => Arc::new(RigRenderer {
                    sprite: mob.sprite.to_owned(),
                    dead_sprite: mob.dead.map(str::to_owned),
                    slim: mob.id == "alex",
                }),
            };
            event.renderers.register(format!("annoyingvillagers:{}", mob.id), renderer);
        }
    }

    fn entity_join_level(
        &self,
        host: &mut dyn ServerHost,
        event: &mut EntityJoinLevelEvent<'_>,
    ) -> Flow {
        if !event.kind.starts_with("annoyingvillagers:") {
            return Flow::Continue;
        }
        let Some(entity) = host.entity(event.entity) else {
            return Flow::Continue;
        };
        let Some(mob) = host.mob(entity) else {
            return Flow::Continue;
        };
        // Original Annoying Villagers mobs are all adult (0.6 x 1.8 hitbox) and
        // never have baby variants. Husk spawn eggs can roll a baby; turn it
        // back into an adult on join before it ticks or saves.
        let _ = mob.set_baby(host, false);
        if let Some(living) = host.living(entity) {
            let _ = living.set_attribute_base(host, "minecraft:scale", 1.0);
        }
        // Add a neutral target goal that scans other custom husk-template mobs;
        // living_change_target below redirects it to the nearest real faction
        // enemy and filters out allies/players where appropriate.
        let goal = GoalSpec::NearestTarget {
            prey: MobFilter::Species(vec![
                "minecraft:husk".to_owned(),
                "minecraft:zombie".to_owned(),
                "minecraft:skeleton".to_owned(),
                "minecraft:creeper".to_owned(),
                "minecraft:spider".to_owned(),
                "minecraft:pillager".to_owned(),
                "minecraft:vindicator".to_owned(),
                "minecraft:witch".to_owned(),
            ]),
            must_see: false,
            must_reach: false,
            interval: 10,
        };
        let _ = mob.add_target_goal(host, 0, &goal);
        Flow::Continue
    }

    fn living_change_target(
        &self,
        host: &dyn mod_api::Host,
        event: &mut LivingChangeTargetEvent<'_>,
    ) -> Flow {
        let mob_entity = event.mob.entity();
        let Some(kind_key) = mob_entity.kind(host) else {
            return Flow::Continue;
        };
        let kind = kind_key.id(host);
        let Some(faction) = faction_of(kind.as_str()) else {
            return Flow::Continue;
        };
        // Vanilla iron golem retaliation: if the game already chose the player
        // as the target (the player attacked it or its village), keep vanilla.
        if faction == Faction::Golem {
            if let Some(target) = *event.new_target {
                if target
                    .entity()
                    .kind(host)
                    .is_some_and(|k| k.id(host) == "minecraft:player")
                {
                    return Flow::Continue;
                }
            }
        }
        let Some(level) = mob_entity.level(host) else {
            return Flow::Continue;
        };
        let Some(pos) = mob_entity.position(host) else {
            return Flow::Continue;
        };
        let range = event
            .mob
            .living()
            .attribute_value(host, "minecraft:follow_range")
            .unwrap_or(32.0)
            .clamp(8.0, 32.0);
        let mut best: Option<(f64, mod_api::LivingRef)> = None;
        let min = [pos[0] - range, pos[1] - 8.0, pos[2] - range];
        let max = [pos[0] + range, pos[1] + 8.0, pos[2] + range];
        if let Some(candidates) = level.entities_in(host, min, max) {
            for other in candidates {
                if other == mob_entity {
                    continue;
                }
                let Some(other_key) = other.kind(host) else {
                    continue;
                };
                let other_kind = other_key.id(host);
                let Some(other_living) = host.living(other) else {
                    continue;
                };
                if !other_living.alive(host).unwrap_or(false) {
                    continue;
                }
                let is_player = other_kind.as_str() == "minecraft:player";
                let target_faction = faction_of(other_kind.as_str());
                let is_vanilla_monster = target_faction.is_none()
                    && !is_player
                    && matches!(other.classification(host), Some(MobCategory::Monster));
                if !can_target(faction, target_faction, is_player, is_vanilla_monster) {
                    continue;
                }
                let Some(other_pos) = other.position(host) else {
                    continue;
                };
                let dx = other_pos[0] - pos[0];
                let dy = other_pos[1] - pos[1];
                let dz = other_pos[2] - pos[2];
                let dist = dx * dx + dy * dy + dz * dz;
                if dist > range * range {
                    continue;
                }
                if best.as_ref().map_or(true, |(best_dist, _)| dist < *best_dist) {
                    best = Some((dist, other_living));
                }
            }
        }
        *event.new_target = best.map(|(_, target)| target);
        Flow::Continue
    }

    fn item_tooltip(&self, host: &dyn mod_api::ClientHost, event: &mut ItemTooltipEvent<'_>) {
        let id = event.stack.item().id(host);
        let Some(def) = find_def(id.as_str()) else {
            return;
        };

        if !event.lines.is_empty() {
            event.lines.push((Text::literal(""), u32::MAX));
        }
        event
            .lines
            .push((Text::literal(format!("◆ 烦人的村民 · {}", def.cat)), C_GOLD));

        if let Some(attack) = def.attack {
            let speed = def.speed.unwrap_or(-2.4);
            event.lines.push((
                Text::literal(format!(
                    "攻击伤害 {:.1} · 攻击速度 {:.1}",
                    1.0 + attack,
                    4.0 + speed
                )),
                C_AQUA,
            ));
        }
        if let Some(armor) = def.armor {
            event.lines.push((
                Text::literal(format!(
                    "护甲 +{:.0} · 盔甲韧性 +{:.1}",
                    armor,
                    def.toughness.unwrap_or(0.0)
                )),
                C_AQUA,
            ));
        }
        if let Some(max_damage) = def.max_damage {
            event.lines.push((
                Text::literal(format!("耐久度 {}", max_damage)),
                C_GREEN,
            ));
        }
        if let Some((faction, rule)) = spawn_egg_faction(id.as_str()) {
            event.lines.push((Text::literal(format!("阵营：{}", faction)), C_GOLD));
            event.lines.push((Text::literal(rule), C_AQUA));
        }
        for line in def.desc {
            event.lines.push((Text::literal(*line), C_TEXT));
        }
    }
}