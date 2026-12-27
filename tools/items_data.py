#!/usr/bin/env python3
"""Canonical item data for the Annoying Villagers item port (99 items including 13 spawn eggs)."""

ITEMS = []


def add(id_, zh, en, cat="特殊", stack=1, template="minecraft:paper", model="generated",
        max_damage=None, attack=None, speed=None, armor=None, toughness=None,
        slot=None, asset=None, ability=None, desc=None):
    ITEMS.append({
        "id": id_, "zh": zh, "en": en, "cat": cat, "stack": stack,
        "template": template, "model": model, "max_damage": max_damage,
        "attack": attack, "speed": speed, "armor": armor, "toughness": toughness,
        "slot": slot, "asset": asset, "ability": ability, "desc": desc or [],
    })


def weapon(id_, zh, en, template, dmg, speed, dur, ability=None, desc=None, cat="武器"):
    add(id_, zh, en, cat=cat, template=template, model="handheld", max_damage=dur,
        attack=dmg, speed=speed, ability=ability, desc=desc)


def shield(id_, zh, en, dur, desc=None):
    add(id_, zh, en, cat="盾牌", template="minecraft:shield", model="handheld",
        max_damage=dur, desc=desc)


def armor(id_, zh, en, slot, armor_v, toughness, dur, asset, desc=None):
    tmpl = {
        "head": "minecraft:diamond_helmet",
        "chest": "minecraft:diamond_chestplate",
        "legs": "minecraft:diamond_leggings",
        "feet": "minecraft:diamond_boots",
    }[slot]
    add(id_, zh, en, cat="护甲", template=tmpl, model="generated", max_damage=dur,
        armor=armor_v, toughness=toughness, slot=slot, asset=asset, desc=desc)


# --- special / utility -----------------------------------------------------
add("enchant_bed_item", "附魔床", "Enchanted Bed", cat="特殊", ability="enchant_bed",
    desc=["承载着附魔力量的床铺。", "右键：获得短暂的生命恢复。"])
add("advanced_fishing_rod", "特制鱼竿", "Advanced Fishing Rod", cat="工具",
    template="minecraft:fishing_rod", model="handheld", max_damage=128, ability="fishing",
    desc=["经过强化的鱼竿，可以正常钓鱼。"])
add("tony_the_fishing_rod", "钓竿托尼", "Tony The Fishing Rod", cat="工具",
    template="minecraft:fishing_rod", model="handheld", max_damage=256, ability="fishing",
    desc=["名叫托尼的传奇鱼竿。"])
add("hook_gun", "钩枪", "Hook Gun", cat="特殊", template="minecraft:paper", model="handheld",
    ability="hook_gun", desc=["发射抓钩的短枪。", "右键：查看使用提示。"])
add("villager_head", "村民头套", "Villager Head", cat="特殊", ability="villager_head",
    desc=["戴上它就能混进村民之中。", "右键：查看使用提示。"])
add("jev_glasses", "杰夫的眼镜", "Jev's Glasses", cat="特殊", desc=["杰夫标志性的眼镜。"])
add("jev_book", "杰夫的书", "Jev's Book", cat="特殊", template="minecraft:book",
    ability="jev_book", desc=["记录着烦人村民世界的秘闻。", "右键：翻阅书页。"])
add("jev_pencil", "杰夫的铅笔", "Jev's Pencil", cat="特殊", desc=["杰夫用来写书的铅笔。"])
add("poison_egg", "毒鸡蛋", "Poison Egg", cat="特殊", desc=["散发着诡异气息的毒蛋。"])
add("crafting_table", "工作台", "Crafting Table", cat="特殊", stack=64, desc=["便携工作台。"])
add("wooden_door", "木门", "Wooden Door", cat="特殊", stack=64, desc=["一扇普通的木门。"])
add("trapdoor", "活板门", "Trap Door", cat="特殊", stack=64, desc=["一块普通的活板门。"])
add("ladder", "梯子", "Ladder", cat="特殊", stack=64, desc=["一段结实的梯子。"])
add("destruction_eye", "毁灭之眼", "Destruction Eye", cat="特殊", ability="destruction_eye",
    desc=["蕴含毁灭能量的神秘眼球。", "右键：唤醒毁灭之力（30 秒冷却）。"])

# --- swords -----------------------------------------------------------------
weapon("legendary_sword", "传奇之剑", "Legendary Sword", "minecraft:netherite_sword",
       9.0, -2.4, 1561, ability="legendary",
       desc=["传说中的英雄之剑。", "右键：获得力量 II、速度 I、抗性提升 I（10 秒）。"])
weapon("blue_demon_trident", "蓝魔三叉戟", "Blue Demon's Trident", "minecraft:netherite_sword",
       9.5, -2.5, 1561, ability="trident",
       desc=["深海蓝魔的武器。", "右键：获得潮涌能量与海豚的恩惠（15 秒）。"])
weapon("darkness_sword", "黑暗之剑", "Darkness's Sword", "minecraft:netherite_sword",
       9.0, -2.4, 1561, ability="darkness",
       desc=["吞噬光线的黑暗之刃。", "右键：获得力量 II、速度 I（8 秒）。"])
weapon("red_steel_axe", "红钢之斧", "Red Steel's Axe", "minecraft:netherite_axe",
       6.4, -3.0, 1680, ability="red_steel",
       desc=["红钢锻造的重斧。", "右键：获得力量 II、防火（8 秒）。"])
weapon("holy_llama_hammer", "圣来电锤", "Holy Llama Hammer", "minecraft:netherite_axe",
       11.0, -3.2, 1561, ability="holy_llama",
       desc=["附带神圣电光的战锤。", "右键：获得吸收 III、抗性提升 II（10 秒）。"])
weapon("black_fire_sword", "黑火剑", "Black Fire Sword", "minecraft:netherite_sword",
       6.5, -2.4, 1561, ability="black_fire",
       desc=["燃烧着黑色火焰的长剑。", "右键：获得防火与力量 I（8 秒）。"])
weapon("blue_flame_sword", "蓝色火焰剑", "Blue Flame Sword", "minecraft:netherite_sword",
       6.0, -2.4, 1561, ability="blue_flame",
       desc=["缠绕蓝色烈焰的长剑。", "右键：获得速度 II（8 秒）。"])
weapon("centranos_sword", "Centrano的剑", "Centranos's Sword", "minecraft:netherite_sword",
       7.0, -2.4, 2031, desc=["Centrano 的佩剑。"])
weapon("clow_sword", "Clow的剑", "Clow's Sword", "minecraft:netherite_sword",
       5.4, -2.2, 1561, desc=["Clow 的佩剑。"])
weapon("hacker_sword", "黑客之剑", "Hacker Sword", "minecraft:netherite_sword",
       5.2, -2.0, 250, desc=["闪烁着绿色数据流的长剑。"])
weapon("netherite_falchion", "下界合金弯刀", "Netherite Falchion", "minecraft:netherite_sword",
       8.6, -2.7, 2031, desc=["厚重的下界合金弯刀。"])
weapon("netherite_sabre", "下界合金军刀", "Netherite Sabre", "minecraft:netherite_sword",
       7.6, -2.4, 2031, desc=["轻快的下界合金军刀。"])
weapon("flanker_hooked_sword", "Flanker的钩剑", "Flanker's Hooked Sword", "minecraft:netherite_sword",
       5.4, -2.2, 1561, desc=["带倒钩的剑刃。"])
weapon("dnax_hooked_sword", "DNAx的钩剑", "DNAx's Hooked Sword", "minecraft:netherite_sword",
       5.4, -2.2, 500, desc=["DNAx 的钩剑。"])
weapon("ruby_sword", "红宝石剑", "Ruby Sword", "minecraft:netherite_sword",
       6.5, -2.4, 2561, ability="ruby", desc=["红宝石打造的利剑。", "右键：获得生命恢复 I（5 秒）。"])
weapon("thunder_diamond_blade", "雷霆钻石刀", "Thunder Diamond Blade", "minecraft:netherite_sword",
       7.0, -2.4, 2561, ability="thunder", desc=["附有雷霆之力的钻石刀。", "右键：获得速度 III（5 秒）。"])
weapon("ruby_knight_sword", "红宝石骑士剑", "Ruby Knight Sword", "minecraft:netherite_sword",
       9.0, -2.4, 1561, desc=["红宝石骑士团的制式长剑。"])
weapon("paladin_sword", "圣骑士之剑", "Paladin's Sword", "minecraft:netherite_sword",
       5.4, -2.3, 1561, desc=["圣骑士的决斗剑。"])
weapon("great_sword", "巨剑", "Great Sword", "minecraft:netherite_sword",
       6.0, -2.8, 1650, ability="great", desc=["需要双手挥舞的巨剑。", "右键：获得力量 III、抗性提升 I（8 秒）。"])
weapon("woopie_the_sword", "Woopie之剑", "Woopie The Sword", "minecraft:netherite_sword",
       6.5, -2.4, 1850, ability="woopie", desc=["俏皮又危险的剑。", "右键：获得跳跃提升 III、缓降（10 秒）。"])

# --- axes / polearms / knives ---------------------------------------------
weapon("earth_axe", "地球之斧", "Earth Axe", "minecraft:netherite_axe",
       9.0, -3.1, 2031, desc=["蕴含大地之力的战斧。"])
weapon("red_axe", "红斧", "Red Axe", "minecraft:netherite_axe",
       5.4, -2.6, 1561, desc=["通体赤红的战斧。"])
weapon("giant_netherite_axe", "巨型下界合金斧", "Giant Netherite Axe", "minecraft:netherite_axe",
       8.5, -3.2, 2031, desc=["需要极大力量才能挥动的巨斧。"])
weapon("exterminator_battleaxe", "Exterminator的战斧", "Exterminator Battleaxe", "minecraft:netherite_axe",
       6.4, -3.0, 1561, desc=["Exterminator 的镶钻战斧。"])
weapon("exterminator_battleaxe_green", "灭者战斧（绿色版）", "Exterminator Battleaxe (Green Variant)", "minecraft:netherite_axe",
       7.2, -3.0, 1561, desc=["Exterminator 的绿宝石战斧。"])
weapon("iron_greataxe", "铁巨斧", "Iron Greataxe", "minecraft:netherite_axe",
       5.4, -3.0, 250, desc=["沉重的铁制巨斧。"])
weapon("netherite_greataxe", "下界合金巨斧", "Netherite Greataxe", "minecraft:netherite_axe",
       8.2, -3.1, 2031, desc=["下界合金锻造的巨斧。"])
weapon("iron_double_bladed_halberd", "铁制双刃戟", "Iron Double Bladed Halberd", "minecraft:netherite_sword",
       5.4, -2.7, 250, desc=["双面开刃的铁戟。"])
weapon("iron_halberd", "铁戟", "Iron Halberd", "minecraft:netherite_sword",
       5.0, -2.6, 250, desc=["步兵长戟。"])
weapon("samantha_the_killer_axe", "杀手斧萨曼莎", "Samantha The Killer Axe", "minecraft:netherite_axe",
       5.4, -2.8, 1561, desc=["名叫萨曼莎的杀手斧。"])
weapon("spear_axe", "矛-斧头", "Spear Axe", "minecraft:netherite_axe",
       6.4, -2.8, 250, desc=["斧与矛的结合体。"])
weapon("netherite_knife", "下界合金刀", "Netherite Knife", "minecraft:netherite_sword",
       6.6, -2.0, 2031, desc=["短小锋利的下界合金刀。"])
weapon("diamond_bolt", "钻石螺栓", "Diamond Bolt", "minecraft:netherite_sword",
       5.0, -2.2, 1561, desc=["钻石制成的弩箭状短刃。"])
weapon("diamond_spear", "钻石矛", "Diamond Spear", "minecraft:netherite_sword",
       7.0, -2.5, 1561, desc=["修长的钻石长矛。"])
weapon("netherite_spear", "下界合金长矛", "Netherite Spear", "minecraft:netherite_sword",
       8.0, -2.5, 2031, desc=["下界合金长矛。"])
weapon("iron_twin_blade_katana", "铁双刃武士刀", "Iron Twin Blade Katana", "minecraft:netherite_sword",
       5.8, -2.2, 250, desc=["双刃结构的铁武士刀。"])
weapon("blackscratcher", "挠背器", "Blackscratcher", "minecraft:netherite_sword",
       5.4, -2.0, 250, desc=["造型奇特的挠背利器。"])

# --- shields ----------------------------------------------------------------
shield("gem_shield", "宝石护盾", "Gem Shield", 600, desc=["镶嵌红宝石的坚固护盾。"])
shield("heater_shield", "加热器盾", "Heater Shield", 500, desc=["经典骑士盾。"])
shield("netherite_shield", "下界合金盾", "Netherite Shield", 1200, desc=["下界合金锻造的厚重盾牌。"])

# --- materials --------------------------------------------------------------
add("compressed_diamond", "压缩钻石", "Compressed Diamond", cat="材料", stack=64,
    desc=["九块钻石块压缩而成的精华材料。"])
add("dark_netherite", "暗黑下界合金", "Dark Netherite", cat="材料", stack=64,
    desc=["散发暗紫色光泽的合金材料。"])
add("ruby", "红宝石", "Ruby", cat="材料", stack=64, desc=["殷红如血的宝石。"])
add("purple_gem", "紫宝石", "Purple Gem", cat="材料", stack=64, desc=["蕴含下界气息的紫宝石。"])

# --- armour -----------------------------------------------------------------
armor("blue_demon_chestplate", "蓝色恶魔胸甲", "Blue Demon Chestplate", "chest", 30.0, 4.0, 775, "blue_demon",
      desc=["蓝魔的胸甲，提供惊人的 30 点护甲。"])
for piece, zh, en, slot, a, t, d in [
    ("helmet", "压缩钻石头盔", "Compressed Diamond Helmet", "head", 7.0, 3.0, 781),
    ("chestplate", "压缩钻石胸甲", "Compressed Diamond Chestplate", "chest", 9.0, 3.0, 1136),
    ("leggings", "压缩钻石护腿", "Compressed Diamond Leggings", "legs", 8.0, 3.0, 1065),
    ("boots", "压缩钻石靴子", "Compressed Diamond Boots", "feet", 5.0, 3.0, 923),
]:
    armor(f"compressed_diamond_{piece}", zh, en, slot, a, t, d, "compressed_diamond")
for piece, zh, en, slot, a, t, d in [
    ("helmet", "赤红宝石头盔", "Ruby Helmet", "head", 5.0, 2.5, 275),
    ("chestplate", "赤红宝石胸甲", "Ruby Chestplate", "chest", 9.0, 2.5, 400),
    ("leggings", "赤红宝石护腿", "Ruby Leggings", "legs", 6.0, 2.5, 375),
    ("boots", "赤红宝石靴子", "Ruby Boots", "feet", 5.0, 2.5, 325),
]:
    armor(f"ruby_{piece}", zh, en, slot, a, t, d, "ruby")
for piece, zh, en, slot, a, t, d in [
    ("helmet", "绿宝石头盔", "Emerald Helmet", "head", 5.0, 2.0, 528),
    ("chestplate", "绿宝石胸甲", "Emerald Chestplate", "chest", 8.0, 2.0, 768),
    ("leggings", "绿宝石护腿", "Emerald Leggings", "legs", 5.0, 2.0, 720),
    ("boots", "绿宝石靴子", "Emerald Boots", "feet", 4.0, 2.0, 624),
]:
    armor(f"emerald_{piece}", zh, en, slot, a, t, d, "emerald")
for piece, zh, en, slot, a, t, d in [
    ("helmet", "淡荧光钻石头盔", "Unlight Diamond Helmet", "head", 5.0, 2.5, 506),
    ("chestplate", "淡荧光钻石胸甲", "Unlight Diamond Chestplate", "chest", 8.0, 2.5, 736),
    ("leggings", "淡荧光钻石护腿", "Unlight Diamond Leggings", "legs", 5.0, 2.5, 690),
    ("boots", "淡荧光钻石靴子", "Unlight Diamond Boots", "feet", 4.0, 2.5, 598),
]:
    armor(f"unlight_diamond_{piece}", zh, en, slot, a, t, d, "unlight_diamond")
armor("villager_scout_helmet", "村民侦察兵头盔", "Villager Scout Helmet", "head", 4.0, 1.0, 275, "villager_scout")
for color, zhc, enc in [("red", "红", "Red"), ("blue", "蓝", "Blue"),
                        ("green", "绿", "Green"), ("purple", "紫", "Purple")]:
    armor(f"{color}_villager_knight_helmet", f"{zhc}村骑头盔", f"{enc} Villager Knight Helmet",
          "head", 5.0, 1.5, 275, f"{color}_villager_knight")
    armor(f"{color}_villager_knight_chestplate", f"{zhc}村骑胸甲", f"{enc} Villager Knight Chestplate",
          "chest", 7.0, 1.5, 400, f"{color}_villager_knight")
armor("villager_knight_leggings", "乡村将军的护腿", "Villager Knight Leggings", "legs", 5.0, 1.5, 375, "red_villager_knight")
armor("villager_knight_boots", "村民将军靴子", "Villager Knight Boots", "feet", 4.0, 1.5, 325, "red_villager_knight")


# --- spawn eggs -------------------------------------------------------------
for eid, zh, en in [
    ("blue_demon_spawn_egg", "蓝色恶魔刷怪蛋", "Blue Demon Spawn Egg"),
    ("villager_scout_spawn_egg", "村民侦察兵刷怪蛋", "Villager Scout Spawn Egg"),
    ("villager_scout_captain_spawn_egg", "村侦队长刷怪蛋", "Villager Scout Captain Spawn Egg"),
    ("blue_villager_knight_spawn_egg", "蓝村骑刷怪蛋", "Blue Villager Knight Spawn Egg"),
    ("green_villager_knight_spawn_egg", "绿村骑刷怪蛋", "Green Villager Knight Spawn Egg"),
    ("red_villager_knight_spawn_egg", "红村骑刷怪蛋", "Red Villager Knight Spawn Egg"),
    ("purple_villager_knight_spawn_egg", "紫村骑将军刷怪蛋", "Purple Villager Knight Spawn Egg"),
    ("iron_golem_warrior_spawn_egg", "铁傀儡战士刷怪蛋", "Iron Golem Warrior Spawn Egg"),
    ("steve_spawn_egg", "Steve刷怪蛋", "Steve Spawn Egg"),
    ("angry_steve_spawn_egg", "愤怒的Steve刷怪蛋", "Angry Steve Spawn Egg"),
    ("alex_spawn_egg", "Alex刷怪蛋", "Alex Spawn Egg"),
    ("chris_spawn_egg", "Chris刷怪蛋", "Chris Spawn Egg"),
    ("jev_spawn_egg", "Jev刷怪蛋", "Jev Spawn Egg"),
]:
    add(eid, zh, en, cat="生物蛋", stack=64, template="minecraft:pig_spawn_egg",
        model="generated", desc=["右键地面可召唤对应生物。"])

assert len(ITEMS) == 99, len(ITEMS)
assert len({i["id"] for i in ITEMS}) == 99