#!/usr/bin/env python3
"""Generate all data/assets for the Annoying Villagers item port and the Rust table."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import av_art
from items_data import ITEMS
from render_items import SRC as MODEL_SRC, resolve_model, resolve_texture

ROOT = Path(__file__).resolve().parent.parent
NS = "annoyingvillagers"
OLD = Path("/tmp/av-old/src/main/resources/assets/annoyingvillagers/textures/models/armor")


def write(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, (dict, list)):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        path.write_text(data, encoding="utf-8")


def rust_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def _vary(c, x, y):
    """Tiny deterministic brightness variation so the layer does not look flat."""
    d = ((x * 7 + y * 13) % 5 - 2) * 6
    return tuple(max(0, min(255, v + d)) for v in c[:3]) + (255,)


def _paint_rect(img, box, colors, front=False, camo=False, cut_face=False, accent=(216, 180, 84)):
    x0, y0, x1, y1 = box
    px = img.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if camo:
                h = (x * 37 + y * 57 + (x // 2) * 11) % 23
                if h < 3:
                    col = colors[3 % len(colors)]
                elif h < 7:
                    col = colors[2 % len(colors)]
                elif h < 12:
                    col = colors[1 % len(colors)]
                else:
                    col = colors[0]
                px[x, y] = _vary(col, x, y)
            else:
                col = colors[0]
                if (x + y) % 9 == 0:
                    col = colors[1 % len(colors)]
                px[x, y] = _vary(col, x, y)
    if front and not camo:
        # dark visor slit + vertical nasal guard, gold/silver rim
        for y in range(y0 + 2, y0 + 4):
            for x in range(x0 + 1, x1 - 1):
                px[x, y] = (24, 24, 28, 255)
        for y in range(y0 + 2, y1 - 2):
            for x in range(x0 + 3, x0 + 5):
                px[x, y] = (24, 24, 28, 255)
        for x in range(x0, x1):
            px[x, y1 - 2] = accent + (255,)
            px[x, y1 - 1] = accent + (255,)
        for y in range(y0, y1):
            px[x0, y] = accent + (255,)
            px[x1 - 1, y] = accent + (255,)
    elif front and camo and cut_face:
        # face opening for scout hood: restore transparency in the middle
        for y in range(y0 + 2, y1 - 1):
            for x in range(x0 + 1, x1 - 1):
                px[x, y] = (0, 0, 0, 0)
        for y in range(y0, y0 + 2):
            for x in range(x0, x1):
                px[x, y] = _vary(colors[0], x, y)
        for x in range(x0, x1):
            px[x, y1 - 1] = _vary(colors[2 % len(colors)], x, y1 - 1)


def _knight_layer(base, palette, accent, camo=False):
    if base is not None:
        img = base.convert("RGBA")
        if img.size != (64, 32):
            img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    else:
        img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    if base is None:
        # standard layer-1 chest + shoulders
        _paint_rect(img, (16, 16, 40, 32), palette, camo=camo, accent=accent)
        _paint_rect(img, (40, 16, 56, 32), palette, camo=camo, accent=accent)
    # six faces of the head cube in the 64x32 armor layout
    top = (8, 0, 16, 8)
    bottom = (16, 0, 24, 8)
    right = (0, 8, 8, 16)
    front = (8, 8, 16, 16)
    left = (16, 8, 24, 16)
    back = (24, 8, 32, 16)
    _paint_rect(img, top, palette, camo=camo, accent=accent)
    _paint_rect(img, bottom, palette, camo=camo, accent=accent)
    _paint_rect(img, right, palette, camo=camo, accent=accent)
    _paint_rect(img, left, palette, camo=camo, accent=accent)
    _paint_rect(img, back, palette, camo=camo, accent=accent)
    _paint_rect(img, front, palette, front=True, camo=camo, cut_face=camo, accent=accent)
    if not camo:
        # helmet band trim on the sides and back
        px = img.load()
        for (x0, y0, x1, y1) in (right, left, back):
            for y in range(y1 - 2, y1):
                for x in range(x0, x1):
                    px[x, y] = accent + (255,)
    return img


def main():
    A = ROOT / "assets" / NS
    D = ROOT / "data" / NS
    for sub in ("items", "models/item", "textures/item", "lang", "equipment",
                "textures/entity/equipment/humanoid",
                "textures/entity/equipment/humanoid_leggings"):
        (A / sub).mkdir(parents=True, exist_ok=True)
    (D / "recipe").mkdir(parents=True, exist_ok=True)
    # Clear stale generated model files so old flat 3D definitions do not linger.
    for p in (A / "models/item").glob("*_3d.json"):
        p.unlink()
    stale_model3d = A / "textures/model3d"
    if stale_model3d.exists():
        shutil.rmtree(stale_model3d)

    zh, en = {}, {}
    for it in ITEMS:
        iid = it["id"]
        zh[f"item.annoyingvillagers.{iid}"] = it["zh"]
        en[f"item.annoyingvillagers.{iid}"] = it["en"]

        # icon: authentic original texture when available, otherwise generated
        override = ROOT / "tools" / "original_textures" / f"{iid}.png"
        if override.exists():
            shutil.copyfile(override, A / "textures/item" / f"{iid}.png")
        else:
            img = av_art.render_av(iid)
            img.save(A / "textures/item" / f"{iid}.png")

        # model: original Blockbench geometry gets a special model so it is truly 3D in
        # the hand, on the ground and in the GUI; flat originals keep the generated model.
        resolved = resolve_model(f"annoyingvillagers:item/{iid}")
        elements = resolved.get("elements") or []
        mapped_tex = {}
        raw_textures = resolved.get("textures", {})
        for tkey, tval in raw_textures.items():
            if not isinstance(tval, str):
                continue
            if tval.startswith("#"):
                mapped_tex[tkey] = tval
                continue
            loc = tval
            if ":" not in loc:
                loc = "minecraft:" + loc
            ns, path = loc.split(":", 1)
            src_tex = MODEL_SRC / ns / "textures" / f"{path}.png"
            if not src_tex.exists() and ns == "annoyingvillager":
                ns = "annoyingvillagers"
                src_tex = MODEL_SRC / ns / "textures" / f"{path}.png"
            if not src_tex.exists():
                # particle typo / missing vanilla helper texture: reuse first real texture
                continue
            # Item models only see sprites stitched into the item atlas. Put the
            # original UV textures under textures/item so vanilla's item atlas
            # picks them up (textures/model3d was not in the atlas -> blank items).
            rel = path[5:] if path.startswith("item/") else path
            dst_name = rel.replace("/", "_")
            dst_path = A / "textures/item" / f"{dst_name}.png"
            Image.open(src_tex).convert("RGBA").save(dst_path)
            mapped_tex[tkey] = f"{NS}:item/{dst_name}"
        # fill any unresolved #references and particle with a valid texture
        valid_vals = [v for v in mapped_tex.values() if not v.startswith("#")]
        first_valid = valid_vals[0] if valid_vals else f"{NS}:item/{iid}"
        for tkey, tval in list(mapped_tex.items()):
            if tval.startswith("#"):
                ref = tval[1:]
                if ref not in mapped_tex or mapped_tex[ref].startswith("#"):
                    mapped_tex[tkey] = first_valid
        if "particle" not in mapped_tex or mapped_tex["particle"].startswith("#"):
            mapped_tex["particle"] = first_valid
        if elements and mapped_tex:
            mapped_elements = []
            for el in elements:
                mapped_elements.append(el)
            part = {"textures": mapped_tex, "elements": mapped_elements}
            if resolved.get("texture_size"):
                part["texture_size"] = resolved["texture_size"]
            write(A / "models/item" / f"{iid}_3d.json", part)
            particle = mapped_tex.get("particle") or next(
                (v for k, v in mapped_tex.items() if k != "particle" and not v.startswith("#")),
                f"{NS}:item/{iid}",
            )
            base = {"textures": {"particle": particle}}
            if resolved.get("display"):
                base["display"] = resolved["display"]
            write(A / "models/item" / f"{iid}.json", base)
            write(A / "items" / f"{iid}.json", {
                "model": {
                    "type": "minecraft:special",
                    "base": f"{NS}:item/{iid}",
                    "model": {"type": f"{NS}:item3d"},
                },
            })
        else:
            parent = "minecraft:item/handheld" if it["model"] == "handheld" else "minecraft:item/generated"
            write(A / "models/item" / f"{iid}.json", {
                "parent": parent,
                "textures": {"layer0": f"{NS}:item/{iid}"},
            })
            write(A / "items" / f"{iid}.json", {
                "model": {"type": "minecraft:model", "model": f"{NS}:item/{iid}"},
            })

    write(A / "lang/zh_cn.json", zh)
    write(A / "lang/en_us.json", en)

    # ---- original entity textures ------------------------------------------
    entity_src = ROOT / "tools" / "entity_textures"
    if entity_src.exists():
        ent_out = A / "textures/entity"
        ent_out.mkdir(parents=True, exist_ok=True)
        for png in entity_src.glob("*.png"):
            shutil.copyfile(png, ent_out / png.name)

    # ---- living entity types (original Annoying Villagers mobs) ------------
    # Every custom mob has its own Rust renderer, so no mob is based on the vanilla
    # villager anymore. Husk avoids daytime burning while still giving hostile AI.
    def snd(ambient, hurt, death):
        return {"ambient": f"annoyingvillagers:{ambient}",
                "hurt": f"annoyingvillagers:{hurt}",
                "death": f"annoyingvillagers:{death}"}

    mobs = {
        "blue_demon": ("minecraft:husk", {
            "minecraft:max_health": 300.0, "minecraft:movement_speed": 0.45,
            "minecraft:attack_damage": 10.0, "minecraft:follow_range": 64.0},
            snd("blue_demon_say", "blue_demon_say_phase_2_release", "blue_demon_say_retreat")),
        "villager_scout": ("minecraft:husk", {
            "minecraft:max_health": 20.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 4.0, "minecraft:follow_range": 32.0},
            snd("villager_scouts_say", "villager_scouts_say_on_fire", "steve_say_on_death")),
        "villager_scout_captain": ("minecraft:husk", {
            "minecraft:max_health": 40.0, "minecraft:movement_speed": 0.38,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 32.0},
            snd("villager_scouts_say", "villager_scouts_say_on_fire", "steve_say_on_death")),
        "blue_villager_knight": ("minecraft:husk", {
            "minecraft:max_health": 30.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 32.0},
            snd("villager_knights_say", "villager_knights_say_on_fire", "steve_say_on_death")),
        "green_villager_knight": ("minecraft:husk", {
            "minecraft:max_health": 30.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 32.0},
            snd("villager_knights_say", "villager_knights_say_on_fire", "steve_say_on_death")),
        "red_villager_knight": ("minecraft:husk", {
            "minecraft:max_health": 30.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 32.0},
            snd("villager_knights_say", "villager_knights_say_on_fire", "steve_say_on_death")),
        "purple_villager_knight": ("minecraft:husk", {
            "minecraft:max_health": 30.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 32.0},
            snd("villager_knights_say", "villager_knights_say_on_fire", "steve_say_on_death")),
        "steve": ("minecraft:husk", {
            "minecraft:max_health": 50.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 64.0},
            snd("steve_say", "steve_say_on_attack", "steve_say_on_death")),
        "angry_steve": ("minecraft:husk", {
            "minecraft:max_health": 250.0, "minecraft:movement_speed": 0.45,
            "minecraft:attack_damage": 10.0, "minecraft:follow_range": 64.0,
            "minecraft:armor": 30.0, "minecraft:armor_toughness": 10.0},
            snd("angry_steve_say", "steve_say_on_attack", "steve_say_on_death")),
        "alex": ("minecraft:husk", {
            "minecraft:max_health": 50.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 64.0},
            snd("alex_say", "alex_say", "steve_say_on_death")),
        "chris": ("minecraft:husk", {
            "minecraft:max_health": 50.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 64.0},
            snd("chris_say_on_spawn", "chris_say_on_spawn", "steve_say_on_death")),
        "jev": ("minecraft:husk", {
            "minecraft:max_health": 50.0, "minecraft:movement_speed": 0.35,
            "minecraft:attack_damage": 6.0, "minecraft:follow_range": 48.0},
            snd("jev_say_on_spawn", "jev_say_when_support_alex", "steve_say_on_death")),
        "iron_golem_warrior": ("minecraft:iron_golem", {}, None),
    }
    et_dir = D / "horizon" / "entity_type"
    et_dir.mkdir(parents=True, exist_ok=True)
    for old in et_dir.glob("*.json"):
        old.unlink()
    for mid, (template, attrs, sounds) in mobs.items():
        data = {"template": template}
        if attrs:
            data["attributes"] = attrs
        if sounds:
            data["sounds"] = sounds
        write(et_dir / f"{mid}.json", data)

    # ---- original Annoying Villagers sound resources ------------------------
    old_assets = Path("/tmp/av-old/src/main/resources/assets/annoyingvillagers")
    snd_json = old_assets / "sounds.json"
    if snd_json.exists():
        shutil.copyfile(snd_json, A / "sounds.json")
    snd_src = old_assets / "sounds"
    if snd_src.exists():
        dst_snd = A / "sounds"
        if dst_snd.exists():
            shutil.rmtree(dst_snd)
        shutil.copytree(snd_src, dst_snd)
        # Original voice files are stereo (89/93). Spatial positioning/attenuation
        # fails on stereo sources in the mobile audio backend, making them audible
        # map-wide. Convert every clip to mono and lower volume/attenuation.
        for ogg in dst_snd.rglob("*.ogg"):
            tmp = ogg.with_suffix(".tmp.ogg")
            r = subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(ogg),
                 "-ac", "1", "-c:a", "libvorbis", "-q:a", "4", str(tmp)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if r.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
                tmp.replace(ogg)
            elif tmp.exists():
                tmp.unlink()
    snd_json_path = A / "sounds.json"
    if snd_json_path.exists():
        sd = json.loads(snd_json_path.read_text(encoding="utf-8"))
        for ev, info in sd.items():
            if not isinstance(info, dict):
                continue
            entries = []
            for entry in info.get("sounds", []):
                if isinstance(entry, str):
                    entry = {"name": entry}
                if isinstance(entry, dict):
                    entry["volume"] = 0.75
                    entry["attenuation_distance"] = 6
                    entry["stream"] = False
                entries.append(entry)
            info["sounds"] = entries
        write(snd_json_path, sd)

    # Normalize all PNGs: old client decoder prefers plain RGBA and power-of-two sizes.
    for png in list((A / "textures/item").glob("*.png")) + list((A / "textures/entity").rglob("*.png")) + list((A / "textures/model3d").glob("*.png")):
        im = Image.open(png)
        if im.mode != "RGBA":
            im = im.convert("RGBA")
        w, h = im.size
        def pot(n):
            p = 1
            while p < n:
                p *= 2
            return p
        nw, nh = pot(w), pot(h)
        if (nw, nh) != (w, h):
            im = im.resize((nw, nh), Image.Resampling.NEAREST)
        im.save(png)

    # ---- armour equipment assets + worn layers -----------------------------
    assets = {
        "blue_demon": ("blue_demon_chestplate_layer.png", "blue_demon_chestplate_layer.png"),
        "compressed_diamond": ("compressed_diamond_armor_layer_1.png", "compressed_diamond_armor_layer_2.png"),
        "ruby": ("ruby_armor_layer_1.png", "ruby_armor_layer_2.png"),
        "emerald": ("emerald_armor_layer_1.png", "emerald_armor_layer_2.png"),
        "unlight_diamond": ("unlight_diamond_layer_1.png", "unlight_diamond_layer_2.png"),
        "villager_scout": ("villager_scout_layer.png", "villager_scout_layer.png"),
        "red_villager_knight": ("red_villager_knight_armor_layer_1.png", "red_villager_knight_armor_layer_2.png"),
        "blue_villager_knight": ("blue_villager_knight_armor_layer.png", "blue_villager_knight_armor_layer.png"),
        "green_villager_knight": ("green_villager_knight_armor_layer.png", "green_villager_knight_armor_layer.png"),
        "purple_villager_knight": ("purple_villager_knight_armor_layer.png", "purple_villager_knight_armor_layer.png"),
    }
    for asset, (l1, l2) in assets.items():
        write(A / "equipment" / f"{asset}.json", {
            "layers": {
                "humanoid": [{"texture": f"{NS}:{asset}"}],
                "humanoid_leggings": [{"texture": f"{NS}:{asset}"}],
            }
        })
        for src_name, dst_dir in ((l1, "humanoid"), (l2, "humanoid_leggings")):
            src = OLD / src_name
            dst = A / "textures/entity/equipment" / dst_dir / f"{asset}.png"
            if src.exists():
                im = Image.open(src).convert("RGBA")
                if im.size != (64, 32):
                    im = im.resize((64, 32), Image.Resampling.NEAREST)
                im.save(dst)

    # The five villager helmets are custom Blockbench models in the Java mod, not a
    # vanilla armor layer. Their old textures had an empty head region (or a 64x64
    # UV atlas), which is why they were invisible when equipped. Paint a proper
    # standard helmet region onto a 64x32 humanoid layer for each of them.
    def icon_palette(item_id, fallback):
        pth = ROOT / "tools" / "original_textures" / f"{item_id}.png"
        if not pth.exists():
            return fallback
        im = Image.open(pth).convert("RGBA")
        counts = {}
        for r, g, b, a in im.getdata():
            if a < 180:
                continue
            # quantise to find the dominant paint colours
            key = (r // 24 * 24, g // 24 * 24, b // 24 * 24)
            counts[key] = counts.get(key, 0) + 1
        ordered = sorted(counts.items(), key=lambda kv: -kv[1])
        cols = [c for c, _ in ordered[:6]]
        return cols or fallback

    knight_specs = {
        "red_villager_knight": ("red_villager_knight_helmet", [(170, 42, 42), (120, 26, 26), (225, 225, 225), (64, 16, 16)], (220, 200, 170)),
        "blue_villager_knight": ("blue_villager_knight_helmet", [(52, 88, 180), (30, 58, 136), (190, 205, 230), (20, 32, 78)], (190, 205, 225)),
        "purple_villager_knight": ("purple_villager_knight_helmet", [(112, 58, 170), (72, 34, 122), (205, 182, 236), (42, 20, 72)], (210, 180, 235)),
        "green_villager_knight": ("green_villager_knight_helmet", [(56, 140, 68), (28, 92, 44), (205, 228, 170), (18, 56, 28)], (224, 200, 108)),
    }
    for asset, (helmet_id, fallback, accent) in knight_specs.items():
        src = OLD / assets[asset][0]
        base = None
        if asset != "green_villager_knight" and src.exists():
            im = Image.open(src).convert("RGBA")
            if im.size == (64, 32):
                base = im
            else:
                # green's original 64x64 sheet is not a usable humanoid UV atlas
                base = None
        palette = fallback
        layer = _knight_layer(base, palette, accent, camo=False)
        for sub in ("humanoid", "humanoid_leggings"):
            layer.save(A / "textures/entity/equipment" / sub / f"{asset}.png")

    # Scout helmet texture was also a 64x64 custom-model atlas; build a camo hood
    # layer with an open front so the villager face remains visible.
    scout_camo = [(216, 222, 224), (172, 184, 190), (92, 108, 118), (128, 96, 68), (238, 240, 236)]
    scout_layer = _knight_layer(None, scout_camo, (205, 172, 95), camo=True)
    for sub in ("humanoid", "humanoid_leggings"):
        scout_layer.save(A / "textures/entity/equipment" / sub / "villager_scout.png")

    # Also normalise every final armor texture to plain RGBA 64x32 for the old client.
    for pth in list((A / "textures/entity/equipment").rglob("*.png")):
        im = Image.open(pth).convert("RGBA")
        if im.size != (64, 32):
            im = im.resize((64, 32), Image.Resampling.NEAREST)
        im.save(pth)

    # ---- recipes -----------------------------------------------------------
    recipes = {}

    def shaped(name, pattern, key, result, count=1):
        recipes[name] = {
            "type": "minecraft:crafting_shaped", "category": "misc",
            "pattern": pattern, "key": key,
            "result": {"id": f"{NS}:{result}" if ":" not in result else result, "count": count},
        }

    def shapeless(name, ingredients, result, count=1):
        recipes[name] = {
            "type": "minecraft:crafting_shapeless", "category": "misc",
            "ingredients": ingredients,
            "result": {"id": f"{NS}:{result}" if ":" not in result else result, "count": count},
        }

    # materials
    shaped("compressed_diamond", ["BBB", "BBB", "BBB"], {"B": "minecraft:diamond_block"},
           "compressed_diamond")
    shapeless("compressed_diamond_unpack", [f"{NS}:compressed_diamond"], "minecraft:diamond_block", 9)
    shaped("ruby", ["RRR", "RDR", "RRR"],
           {"R": "minecraft:redstone_block", "D": "minecraft:diamond"}, "ruby")
    shaped("dark_netherite", ["DBD", "BNB", "DBD"],
           {"D": "minecraft:diamond", "B": "minecraft:iron_block", "N": "minecraft:netherite_ingot"},
           "dark_netherite")
    shaped("purple_gem", ["SRS", "RDR", "SRS"],
           {"S": "minecraft:netherite_scrap", "R": f"{NS}:ruby", "D": "minecraft:diamond"},
           "purple_gem")

    # armour sets
    apat = {
        "helmet": (["MMM", "M M"], "helmet"),
        "chestplate": (["M M", "MMM", "MMM"], "chestplate"),
        "leggings": (["MMM", "M M", "M M"], "leggings"),
        "boots": (["M M", "M M"], "boots"),
    }
    for mat, set_ids in [
        (f"{NS}:compressed_diamond", "compressed_diamond"),
        (f"{NS}:ruby", "ruby"),
        ("minecraft:emerald_block", "emerald"),
    ]:
        for piece, (pat, suffix) in apat.items():
            shaped(f"{set_ids}_{piece}", pat, {"M": mat}, f"{set_ids}_{suffix}")
    for piece in ("helmet", "chestplate", "leggings", "boots"):
        pat = {"helmet": [" F ", "FDF", " F "], "chestplate": [" F ", "FDF", " F "],
               "leggings": [" F ", "FDF", " F "], "boots": [" F ", "FDF", " F "]}[piece]
        shaped(f"unlight_diamond_{piece}", pat,
               {"F": "minecraft:flint", "D": f"minecraft:diamond_{piece}"},
               f"unlight_diamond_{piece}")
    shaped("blue_demon_chestplate", ["DND", "NHN", "DND"],
           {"D": "minecraft:diamond", "N": f"{NS}:dark_netherite", "H": "minecraft:heart_of_the_sea"},
           "blue_demon_chestplate")
    shaped("villager_scout_helmet", ["LLL", "LFL"], {"L": "minecraft:leather", "F": "minecraft:feather"},
           "villager_scout_helmet")
    for color in ("red", "blue", "green", "purple"):
        shaped(f"{color}_villager_knight_helmet", ["III", "IDI"],
               {"I": "minecraft:iron_ingot", "D": f"minecraft:{color}_dye"},
               f"{color}_villager_knight_helmet")
        shaped(f"{color}_villager_knight_chestplate", ["III", "IDI", "III"],
               {"I": "minecraft:iron_ingot", "D": f"minecraft:{color}_dye"},
               f"{color}_villager_knight_chestplate")
    shaped("villager_knight_leggings", ["III", "I I", "I I"], {"I": "minecraft:iron_ingot"},
           "villager_knight_leggings")
    shaped("villager_knight_boots", ["I I", "I I"], {"I": "minecraft:iron_ingot"},
           "villager_knight_boots")

    # shields
    shaped("gem_shield", ["IWI", "WEW", "IWI"],
           {"I": "minecraft:iron_ingot", "W": "minecraft:oak_planks", "E": "minecraft:emerald"},
           "gem_shield")
    shaped("heater_shield", ["I I", "III", " I "], {"I": "minecraft:iron_ingot"}, "heater_shield")
    shaped("netherite_shield", ["INI", "IHI", " I "],
           {"I": "minecraft:netherite_ingot", "N": f"{NS}:dark_netherite", "H": "minecraft:heart_of_the_sea"},
           "netherite_shield")

    # weapons: explicit recipe per item (material + shape)
    W = {
        "legendary_sword": ("sword", "minecraft:gold_block", "minecraft:nether_star"),
        "blue_demon_trident": ("trident", "minecraft:diamond_block", f"{NS}:dark_netherite"),
        "darkness_sword": ("sword", f"{NS}:dark_netherite", "minecraft:nether_star"),
        "red_steel_axe": ("battleaxe", "minecraft:iron_block", f"{NS}:ruby"),
        "holy_llama_hammer": ("hammer", "minecraft:gold_block", "minecraft:nether_star"),
        "black_fire_sword": ("sword", "minecraft:coal_block", "minecraft:blaze_rod"),
        "blue_flame_sword": ("sword", "minecraft:lapis_block", "minecraft:blaze_rod"),
        "centranos_sword": ("sword", "minecraft:iron_block", "minecraft:diamond"),
        "clow_sword": ("sword", "minecraft:iron_block", f"{NS}:ruby"),
        "hacker_sword": ("rapier", "minecraft:emerald_block", "minecraft:redstone_block"),
        "netherite_falchion": ("cleaver", f"{NS}:dark_netherite", "minecraft:netherite_ingot"),
        "netherite_sabre": ("sword", f"{NS}:dark_netherite", "minecraft:netherite_ingot"),
        "flanker_hooked_sword": ("sword", "minecraft:iron_block", "minecraft:tripwire_hook"),
        "dnax_hooked_sword": ("sword", f"{NS}:dark_netherite", "minecraft:tripwire_hook"),
        "ruby_sword": ("sword", f"{NS}:ruby", f"{NS}:ruby"),
        "thunder_diamond_blade": ("sword", "minecraft:diamond_block", "minecraft:lightning_rod"),
        "ruby_knight_sword": ("sword", f"{NS}:ruby", "minecraft:gold_block"),
        "paladin_sword": ("sword", "minecraft:gold_block", "minecraft:diamond_block"),
        "great_sword": ("greatsword", f"{NS}:dark_netherite", "minecraft:netherite_block"),
        "woopie_the_sword": ("sword", "minecraft:copper_block", "minecraft:gold_block"),
        "earth_axe": ("battleaxe", "minecraft:emerald_block", "minecraft:diamond_block"),
        "red_axe": ("axe", "minecraft:redstone_block", "minecraft:iron_block"),
        "giant_netherite_axe": ("greatsword", "minecraft:netherite_block", f"{NS}:dark_netherite"),
        "exterminator_battleaxe": ("battleaxe", "minecraft:diamond_block", "minecraft:diamond_axe"),
        "exterminator_battleaxe_green": ("battleaxe", "minecraft:emerald_block", "minecraft:diamond_axe"),
        "iron_greataxe": ("greatsword", "minecraft:iron_block", "minecraft:iron_axe"),
        "netherite_greataxe": ("greatsword", f"{NS}:dark_netherite", "minecraft:netherite_axe"),
        "iron_double_bladed_halberd": ("halberd", "minecraft:iron_block", "iron_halberd"),
        "iron_halberd": ("halberd", "minecraft:iron_block", "minecraft:iron_axe"),
        "samantha_the_killer_axe": ("battleaxe", "minecraft:redstone_block", "minecraft:iron_axe"),
        "spear_axe": ("axe", "minecraft:iron_block", "minecraft:iron_axe"),
        "netherite_knife": ("dagger", f"{NS}:dark_netherite", "minecraft:netherite_ingot"),
        "diamond_bolt": ("dagger", "minecraft:diamond_block", "minecraft:crossbow"),
        "diamond_spear": ("spear", "minecraft:diamond_block", "minecraft:diamond"),
        "netherite_spear": ("spear", f"{NS}:dark_netherite", "minecraft:netherite_ingot"),
        "iron_twin_blade_katana": ("katana", "minecraft:iron_block", "minecraft:iron_sword"),
        "blackscratcher": ("dagger", "minecraft:iron_block", "minecraft:string"),
    }
    patterns = {
        "sword": ([" M ", " M ", " S "], "M", "S"),
        "greatsword": (["MMM", "MMM", " S "], "M", "S"),
        "rapier": (["  M", " M ", "S  "], "M", "S"),
        "cleaver": ([" M ", "MMM", " S "], "M", "S"),
        "axe": (["MM", "MS", " S"], "M", "S"),
        "battleaxe": (["MMM", "M M", " S "], "M", "S"),
        "halberd": ([" MM", "  S", " S "], "M", "S"),
        "spear": (["  M", " S ", "S  "], "M", "S"),
        "trident": (["M M", "MMM", " S "], "M", "S"),
        "hammer": (["MMM", "MSM", " S "], "M", "S"),
        "katana": (["  M", " S ", "M  "], "M", "S"),
        "dagger": ([" M ", " S "], "M", "S"),
    }
    for iid, (shape, mat, handle) in W.items():
        pat, mk, sk = patterns[shape]
        shaped(iid, pat, {mk: mat, sk: handle if handle.startswith(("minecraft:", f"{NS}:")) else f"{NS}:{handle}"}, iid)

    # misc / special
    shapeless("enchant_bed_item",
              ["minecraft:white_bed", "minecraft:end_crystal", "minecraft:enchanted_book", "minecraft:nether_star"],
              "enchant_bed_item")
    shapeless("advanced_fishing_rod",
              ["minecraft:fishing_rod", "minecraft:diamond", "minecraft:string", "minecraft:string"],
              "advanced_fishing_rod")
    shapeless("tony_the_fishing_rod",
              ["minecraft:fishing_rod", "minecraft:hay_block", "minecraft:gold_ingot"],
              "tony_the_fishing_rod")
    shapeless("hook_gun",
              ["minecraft:iron_ingot", "minecraft:iron_ingot", "minecraft:flint", "minecraft:string", "minecraft:stick"],
              "hook_gun")
    shaped("villager_head", ["LLL", "LFL", " S "],
           {"L": "minecraft:leather", "F": "minecraft:feather", "S": "minecraft:string"},
           "villager_head")
    shaped("jev_glasses", ["IGI", "L L"],
           {"I": "minecraft:iron_ingot", "G": "minecraft:glass", "L": "minecraft:gold_ingot"},
           "jev_glasses")
    shapeless("jev_book", ["minecraft:book", "minecraft:gold_ingot", "minecraft:amethyst_shard"], "jev_book")
    shapeless("jev_pencil", ["minecraft:stick", "minecraft:gold_ingot", "minecraft:black_dye"], "jev_pencil")
    shapeless("poison_egg", ["minecraft:egg", "minecraft:spider_eye", "minecraft:fermented_spider_eye"], "poison_egg")
    shapeless("crafting_table", ["minecraft:crafting_table"], "crafting_table")
    shapeless("wooden_door", ["minecraft:oak_door"], "wooden_door")
    shapeless("trapdoor", ["minecraft:oak_trapdoor"], "trapdoor")
    shapeless("ladder", ["minecraft:ladder"], "ladder")
    shaped("destruction_eye", ["GEG", "ENE", "GEG"],
           {"G": "minecraft:gold_ingot", "E": "minecraft:ender_eye", "N": "minecraft:nether_star"},
           "destruction_eye")

    # write recipes; clear stale generated recipes first
    for old_file in (D / "recipe").glob("*.json"):
        old_file.unlink()
    for name, data in recipes.items():
        write(D / "recipe" / f"{name}.json", data)

    # ---- mod icon ----------------------------------------------------------
    icon = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    bg = Image.new("RGBA", (128, 128), (22, 28, 52, 255))
    d = ImageDraw.Draw(bg)
    for y in range(128):
        t = y / 127.0
        d.line([(0, y), (128, y)], fill=(int(28 + 30 * t), int(28 + 18 * t), int(58 + 34 * t), 255))
    hero = av_art.render_av("legendary_sword").resize((108, 108), Image.Resampling.LANCZOS)
    head = av_art.render_av("villager_head").resize((62, 62), Image.Resampling.LANCZOS)
    bg.alpha_composite(hero, (20, 10))
    bg.alpha_composite(head, (4, 58))
    mask = Image.new("L", (128, 128), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 127, 127], radius=22, fill=255)
    icon.paste(bg, (0, 0), mask)
    icon.save(ROOT / "icon.png")

    # ---- Rust content table ------------------------------------------------
    lines = [
        "// Generated by tools/gen_assets.py. Do not edit by hand.",
        "",
        "pub struct ItemDef {",
        "    pub id: &'static str,",
        "    pub template: &'static str,",
        "    pub max_stack: u8,",
        "    pub max_damage: Option<i32>,",
        "    pub attack: Option<f64>,",
        "    pub speed: Option<f64>,",
        "    pub armor: Option<f64>,",
        "    pub toughness: Option<f64>,",
        "    pub slot: Option<&'static str>,",
        "    pub asset: Option<&'static str>,",
        "    pub zh: &'static str,",
        "    pub en: &'static str,",
        "    pub cat: &'static str,",
        "    pub desc: &'static [&'static str],",
        "    pub ability: Option<&'static str>,",
        "}",
        "",
        "pub const ITEMS: &[ItemDef] = &[",
    ]

    def opt(v, kind="str"):
        if v is None:
            return "None"
        if kind == "num":
            return f"Some({float(v)!r})"
        if kind == "int":
            return f"Some({int(v)})"
        return f"Some({rust_str(v)})"

    for it in ITEMS:
        desc = ", ".join(rust_str(x) for x in it["desc"])
        lines += [
            "    ItemDef {",
            f"        id: {rust_str(it['id'])},",
            f"        template: {rust_str(it['template'])},",
            f"        max_stack: {it['stack']},",
            f"        max_damage: {opt(it['max_damage'], 'int')},",
            f"        attack: {opt(it['attack'], 'num')},",
            f"        speed: {opt(it['speed'], 'num')},",
            f"        armor: {opt(it['armor'], 'num')},",
            f"        toughness: {opt(it['toughness'], 'num')},",
            f"        slot: {opt(it['slot'])},",
            f"        asset: {opt(it['asset'])},",
            f"        zh: {rust_str(it['zh'])},",
            f"        en: {rust_str(it['en'])},",
            f"        cat: {rust_str(it['cat'])},",
            f"        desc: &[{desc}],",
            f"        ability: {opt(it['ability'])},",
            "    },",
        ]
    lines += ["];", ""]
    write(ROOT / "src" / "content_table.rs", "\n".join(lines))

    print(f"generated {len(ITEMS)} items, {len(assets)} armour assets, {len(recipes)} recipes")


if __name__ == "__main__":
    main()