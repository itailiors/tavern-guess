import sys, json, re, xml.etree.ElementTree as ET
from collections import Counter
src, out = sys.argv[1], sys.argv[2]
SETS = {  # code: (name, year)
 2:("Basic",2014),3:("Classic",2014),1635:("Basic & Classic",2014),4:("Hall of Fame",2014),12:("Curse of Naxxramas",2014),13:("Goblins vs Gnomes",2014),
 14:("Blackrock Mountain",2015),15:("The Grand Tournament",2015),20:("League of Explorers",2015),
 21:("Whispers of the Old Gods",2016),23:("One Night in Karazhan",2016),25:("Mean Streets of Gadgetzan",2016),
 27:("Journey to Un'Goro",2017),1001:("Knights of the Frozen Throne",2017),1004:("Kobolds & Catacombs",2017),
 1125:("The Witchwood",2018),1127:("The Boomsday Project",2018),1129:("Rastakhan's Rumble",2018),
 1130:("Rise of Shadows",2019),1158:("Saviors of Uldum",2019),1347:("Descent of Dragons",2019),1403:("Galakrond's Awakening",2020),
 1463:("Demon Hunter Initiate",2020),1414:("Ashes of Outland",2020),1443:("Scholomance Academy",2020),1466:("Darkmoon Faire",2020),
 1525:("Forged in the Barrens",2021),1578:("United in Stormwind",2021),1626:("Fractured in Alterac Valley",2021),
 1658:("Voyage to the Sunken City",2022),1691:("Murder at Castle Nathria",2022),1776:("March of the Lich King",2022),1869:("Path of Arthas",2022),
 1809:("Festival of Legends",2023),1858:("TITANS",2023),1898:("Caverns of Time",2023),1892:("Showdown in the Badlands",2023),
 1897:("Whizbang's Workshop",2024),1905:("Perils in Paradise",2024),1935:("The Great Dark Beyond",2024),
 1946:("Into the Emerald Dream",2025),1952:("The Lost City of Un'Goro",2025),1957:("Across the Timeways",2025),
 1980:("Cataclysm",2026),1988:("Escape from Violet Hold",2026),1994:("Reign of the Black Empire",2026)}
CLS = {1:"Death Knight",2:"Druid",3:"Hunter",4:"Mage",5:"Paladin",6:"Priest",7:"Rogue",8:"Shaman",9:"Warlock",10:"Warrior",12:"Neutral",14:"Demon Hunter"}
TYPES = {4:"Minion",5:"Spell",7:"Weapon",3:"Hero",39:"Location"}
RAR = {1:"Common",2:"Free",3:"Rare",4:"Epic",5:"Legendary"}
RACE = {14:"Murloc",15:"Demon",17:"Mech",18:"Elemental",20:"Beast",21:"Totem",23:"Pirate",24:"Dragon",26:"All",43:"Quilboar",2:"Draenei",11:"Undead",92:"Naga"}
SCH = {1:"Arcane",2:"Fire",3:"Frost",4:"Nature",5:"Holy",6:"Shadow",7:"Fel"}
KW = ["Battlecry","Deathrattle","Taunt","Rush","Charge","Discover","Secret","Divine Shield","Lifesteal","Stealth","Overload","Combo","Choose One","Freeze","Poisonous","Dormant","Corrupt","Reborn","Tradeable","Spell Damage","Windfury","Immune","Silence","Outcast","Questline","Quest","Sidequest","Dredge","Elusive","Honorable Kill","Infuse","Inspire","Frenzy","Spellburst","Echo","Adapt","Overkill","Lackey","Magnetic","Invoke","Twinspell","Recruit","Jade Golem","Manathirst","Colossal","Corpse","Start of Game","Reward","Finale","Excavate","Quickdraw","Forge","Titan","Miniaturize","Gigantify","Starship","Imbue","Overheal","Kindred","Herald","Rewind","Tourist","Spellcraft"]
ALIAS = {"frozen":"Freeze","freezes":"Freeze","overloaded":"Overload","invoked":"Invoke","trade":"Tradeable","battlecries":"Battlecry","divine_shield":"Divine Shield"}
def canon(bolds):
    out = set()
    for b in bolds:
        b = re.sub(r'<[^>]+>', '', b)
        for part in re.split(r'\s+and\s+|,', b):
            q = re.sub(r'\s+', ' ', part).strip().lower().strip(':.- ')
            if q in ALIAS: out.add(ALIAS[q]); continue
            for k in KW:
                if q.startswith(k.lower()): out.add(k); break
    return sorted(out)
cards = []; races_seen = Counter()
for ev, e in ET.iterparse(src):
    if e.tag != 'Entity':
        continue
    t = {}; loc = {}
    for tag in e.findall('Tag'):
        n = tag.get('name')
        if tag.get('type') == 'LocString':
            x = tag.find('enUS'); loc[n] = x.text if x is not None and x.text else ''
        else:
            t[n] = tag.get('value')
    cid = e.get('CardID')
    e.clear()
    if t.get('COLLECTIBLE') != '1':
        continue
    s = int(t.get('CARD_SET', 0) or 0)
    ty = int(t.get('CARDTYPE', 0) or 0)
    if s not in SETS or ty not in TYPES:
        continue
    r = int(t.get('CARDRACE', 0) or 0)
    if ty == 4 and r: races_seen[r] += 1
    cl = int(t.get('CLASS', 12) or 12); cls = [cl]
    mc = int(t.get('MULTIPLE_CLASSES', 0) or 0)
    if mc:
        cls = [k for k in CLS if mc & (1 << (k - 1))] or cls
    text = loc.get('CARDTEXT', '')
    kws = canon(re.findall(r'<b>(.*?)</b>', text, re.S))
    _unused = sorted({re.sub(r'[:\s.,]+$', '', re.sub(r'\s+', ' ', k)).strip() for k in re.findall(r'<b>(.*?)</b>', text, re.S)} - {''})
    plain = re.sub(r'<[^>]+>', '', text).replace('_', ' ').replace('\n', ' ').replace('&', ' ')
    plain = re.sub(r'[\$#](\d+)', r'\1', plain); plain = plain.replace('[x]', ''); plain = re.sub(r'\s+', ' ', plain).strip()
    def num(k):
        v = t.get(k); return int(v) if v not in (None, '') else None
    hp = None
    if ty == 4: hp = num('HEALTH') or 0
    elif ty == 7: hp = num('DURABILITY') or num('HEALTH') or 0
    elif ty == 3: hp = num('ARMOR') or 0
    elif ty == 39: hp = num('HEALTH') or 0
    cards.append(dict(id=cid, n=loc.get('CARDNAME', ''), set=s, ty=TYPES[ty], cls=[CLS.get(c, 'Neutral') for c in cls],
        r=RAR.get(num('RARITY') or 0, 'Free'), c=num('COST') or 0,
        a=(num('ATK') or 0) if ty in (4, 7) else None, h=hp,
        tr=RACE.get(r) if ty == 4 else (SCH.get(num('SPELL_SCHOOL') or 0) if ty == 5 else None),
        kw=kws, tx=plain, fl=re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', loc.get('FLAVORTEXT', ''))).strip()))
order = {k: i for i, k in enumerate(SETS)}
best = {}
for c in cards:
    k = c['n']
    if k not in best or order[c['set']] < order[best[k]['set']]:
        best[k] = c
cards = sorted(best.values(), key=lambda c: c['n'])
kc = Counter(k for c in cards for k in c['kw'])
print(len(cards), races_seen.most_common())
print(kc.most_common(80))
print(Counter(SETS[c['set']][0] for c in cards))
json.dump(cards, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
