#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Usage: python3 encounter_importer.py -E="Mastersheet - Encounters.csv" -S="Mastersheet - Special Encounters.csv" -O

Rips the contents of a provided csv containing encounter data and produces code.
-E is the main encounter file if provided, and -S is the special encounter tables file
If -O is provided, output files to current folder instead of correct locations
"""

import csv
import re
import sys

from pokemon_data import *

def main():
	main_path = 'Mastersheet - Encounters.csv'
	special_path = 'Mastersheet - Special Encounters.csv'
	output_to_local = False
	for arg in sys.argv[1:]:
		if arg.startswith('-E='):
			main_path = arg[3:].strip('"')
		elif arg.startswith('-S='):
			special_path = arg[3:].strip('"')
		elif arg == '-O':
			output_to_local = True

	with open(main_path) as f:
		reader = csv.reader(f)
		data = []
		for row in reader:
			data.append(row)

	routes = {}
	for i in range(1, len(data[0]), 2):
		route_name = data[1][i+1]
		routes[route_name] = {}

		routes[route_name]['chances'] = (data[2][i+1].strip('%'), data[10][i+1].strip('%'), data[18][i+1].strip('%'), data[26][i+1].strip('%'))
		day = []
		night = []
		morning = []
		surf = []
		if routes[route_name]['chances'][0]:
			for j in range(7):
				day.append((data[3+j][i], convert_data_name(data[3+j][i+1])))
				night.append((data[11+j][i], convert_data_name(data[11+j][i+1])))
				morning.append((data[19+j][i], convert_data_name(data[19+j][i+1])))

		if routes[route_name]['chances'][3]:
			for j in range(3):
				surf.append((data[27+j][i], convert_data_name(data[27+j][i+1])))

		routes[route_name]['day'] = day
		routes[route_name]['night'] = night
		routes[route_name]['morning'] = morning
		routes[route_name]['surf'] = surf
		routes[route_name]['fishing'] = data[30][i+1]
		routes[route_name]['headbutt'] = data[61][i+1]
		routes[route_name]['rock'] = data[76][i+1]

		if not routes[route_name]['fishing']:
			routes[route_name]['fishing'] = 'None'

	with open(special_path) as f:
		reader = csv.reader(f)
		data = []
		for row in reader:
			data.append(row)

	fishing_tables = {}
	fishing_time_groups = []
	headbutt_tables = {}
	rocksmash_tables = {}
	for i in range(1, len(data[0]), 2):
		fish_name = data[1][i+1]
		if fish_name:
			day = []
			night = []
			for j in range(3):
				day.append((data[4+j][i], convert_data_name(data[4+j][i+1])))
			for j in range(4):
				day.append((data[8+j][i], convert_data_name(data[8+j][i+1])))
			for j in range(4):
				day.append((data[13+j][i], convert_data_name(data[13+j][i+1])))
			for j in range(3):
				night.append((data[19+j][i], convert_data_name(data[19+j][i+1])))
			for j in range(4):
				night.append((data[23+j][i], convert_data_name(data[23+j][i+1])))
			for j in range(4):
				night.append((data[28+j][i], convert_data_name(data[28+j][i+1])))
			if day != night:
				for j in range(11):
					if day[j] != night[j]:
						group = (day[j][0], day[j][1], night[j][0], night[j][1])
						if group in fishing_time_groups:
							day[j] = f'time_group {fishing_time_groups.index(group)}'
						else:
							day[j] = f'time_group {len(fishing_time_groups)}'
							fishing_time_groups.append(group)
			fishing_tables[fish_name] = day

		headbutt_name = data[32][i+1]
		if headbutt_name:
			table = []
			for j in range(6):
				table.append((data[34+j][i], convert_data_name(data[34+j][i+1])))
			for j in range(6):
				table.append((data[41+j][i], convert_data_name(data[41+j][i+1])))
			headbutt_tables[headbutt_name] = table

		rocksmash_name = data[47][i+1]
		if rocksmash_name:
			table = []
			for j in range(2):
				table.append((data[48+j][i], convert_data_name(data[48+j][i+1])))
			rocksmash_tables[rocksmash_name] = table

	# Grass
	maps = []
	for route in JOHTO_ROUTES:
		if route not in routes:
			print(f'Unknown route: {route}')
			continue
		if not routes[route]['chances'][0]:
			continue
		lines = []
		lines.append(f'GearWildGrass_{route}:')
		lines.append('')
		lines.append(f'\tdef_grass_wildmons {route}')
		lines.append(f'\tdb {routes[route]["chances"][2]} percent, {routes[route]["chances"][0]} percent, {routes[route]["chances"][1]} percent ; encounter rates: morn/day/nite')
		lines.append(f'\t; morn')
		for e in routes[route]['morning']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append(f'\t; day')
		for e in routes[route]['day']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append(f'\t; nite')
		for e in routes[route]['night']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append('\tend_grass_wildmons')
		maps.append('\n'.join(lines))
	out = '; Johto Pokémon in grass\n\nJohtoGrassWildMons:\n' + '\n'.join(maps) + '\n\n\tdb -1; end\n'
	path = 'johto_grass.asm'
	if not output_to_local:
		path = '../data/wild/' + path
	with open(path, 'w') as f:
		f.write(out)

	maps = []
	for route in KANTO_ROUTES:
		if route not in routes:
			print(f'Unknown route: {route}')
			continue
		if not routes[route]['chances'][0]:
			continue
		lines = []
		lines.append(f'GearWildGrass_{route}:')
		lines.append('')
		lines.append(f'\tdef_grass_wildmons {route}')
		lines.append(f'\tdb {routes[route]["chances"][2]} percent, {routes[route]["chances"][0]} percent, {routes[route]["chances"][1]} percent ; encounter rates: morn/day/nite')
		lines.append(f'\t; morn')
		for e in routes[route]['morning']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append(f'\t; day')
		for e in routes[route]['day']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append(f'\t; nite')
		for e in routes[route]['night']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append('\tend_grass_wildmons')
		maps.append('\n'.join(lines))
	out = '; Kanto Pokémon in grass\n\nKantoGrassWildMons:\n' + '\n'.join(maps) + '\n\n\tdb -1; end\n'
	path = 'kanto_grass.asm'
	if not output_to_local:
		path = '../data/wild/' + path
	with open(path, 'w') as f:
		f.write(out)

	# Surf
	maps = []
	for route in JOHTO_ROUTES:
		if route not in routes:
			print(f'Unknown route: {route}')
			continue
		if not routes[route]['chances'][3]:
			continue
		lines = []
		lines.append(f'GearWildWater_{route}:')
		lines.append('')
		lines.append(f'\tdef_water_wildmons {route}')
		lines.append(f'\tdb {routes[route]["chances"][3]} percent ; encounter rate')
		for e in routes[route]['surf']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append('\tend_water_wildmons')
		maps.append('\n'.join(lines))
	out = '; Johto Pokémon in water\n\nJohtoWaterWildMons:\n' + '\n'.join(maps) + '\n\n\tdb -1; end\n'
	path = 'johto_water.asm'
	if not output_to_local:
		path = '../data/wild/' + path
	with open(path, 'w') as f:
		f.write(out)

	maps = []
	for route in KANTO_ROUTES:
		if route not in routes:
			print(f'Unknown route: {route}')
			continue
		if not routes[route]['chances'][3]:
			continue
		lines = []
		lines.append(f'GearWildWater_{route}:')
		lines.append('')
		lines.append(f'\tdef_water_wildmons {route}')
		lines.append(f'\tdb {routes[route]["chances"][3]} percent ; encounter rate')
		for e in routes[route]['surf']:
			lines.append(f'\tdb {e[0]}, {e[1]}')
		lines.append('\tend_water_wildmons')
		maps.append('\n'.join(lines))
	out = '; Kanto Pokémon in water\n\nKantoWaterWildMons:\n' + '\n'.join(maps) + '\n\n\tdb -1; end\n'
	path = 'kanto_water.asm'
	if not output_to_local:
		path = '../data/wild/' + path
	with open(path, 'w') as f:
		f.write(out)

	# Headbutt/Rock
	names = [*headbutt_tables.keys(), *rocksmash_tables.keys()]
	out = 'TreeMons::\n; entries correspond to TREEMON_SET_* constants\n\ttable_width 2, TreeMons\n'
	treemon_entries = [f'	dw TreeMonSet_{name}' for name in headbutt_tables]
	# Pokégear/Pokédex: RockSmashMons marks where the Rock Smash sets start
	treemon_entries += ['RockSmashMons::'] if rocksmash_tables else []
	treemon_entries += [f'	dw TreeMonSet_{name}' for name in rocksmash_tables]
	out += '\n'.join(treemon_entries)
	out += '\n\tassert_table_length NUM_TREEMON_SETS\n\n; Two tables each (common, rare).\n; Structure:\n;	db  %, species, level'
	headbutt_chances = ['50','15','10','10',' 5',' 5']
	rock_chances = ['90','10']
	for table in headbutt_tables:
		out += f'\n\nTreeMonSet_{table}:\n; common\n'
		for i in range(6):
			out += f'\tdb {headbutt_chances[i]}, {headbutt_tables[table][i][1]}, {headbutt_tables[table][i][0]}\n'
		out += '\tdb -1\n.Rare:\n; rare\n'
		for i in range(6):
			out += f'\tdb {headbutt_chances[i]}, {headbutt_tables[table][6+i][1]}, {headbutt_tables[table][6+i][0]}\n'
		out += '\tdb -1'
	for table in rocksmash_tables:
		out += f'\n\nTreeMonSet_{table}:\n'
		for i in range(2):
			out += f'\tdb {rock_chances[i]}, {rocksmash_tables[table][i][1]}, {rocksmash_tables[table][i][0]}\n'
		out += '\tdb -1'
	out += '\n'
	path = 'treemons.asm'
	if not output_to_local:
		path = '../data/wild/' + path
	with open(path, 'w') as f:
		f.write(out)

	with open('../constants/pokemon_data_constants.asm') as f:
		data = f.read()
	out = '; treemon sets\n; TreeMons indexes (see data/wild/treemons.asm)\n\tconst_def\n'
	out += '\n'.join(f'\tconst TREEMON_SET_{convert_data_name(name)}' for name in names)
	out += '\nNUM_TREEMON_SETS EQU const_value'
	data = re.sub(r'; treemon sets[\s\S]*NUM_TREEMON_SETS EQU const_value', out, data)
	path = 'pokemon_data_constants.asm'
	if not output_to_local:
		path = '../constants/' + path
	with open(path, 'w') as f:
		f.write(data)

	out = 'treemon_map: MACRO\n	map_id \\1\n	db \\2 ; treemon set\nENDM\n\nTreeMonMaps::\n'
	for route in routes:
		if routes[route]['headbutt']:
			out += f'\ttreemon_map {route}, TREEMON_SET_{convert_data_name(routes[route]["headbutt"])}\n'
	out += '\tdb -1\n\nRockMonMaps::\n'
	for route in routes:
		if routes[route]['rock']:
			out += f'\ttreemon_map {route}, TREEMON_SET_{convert_data_name(routes[route]["rock"])}\n'
	out += '\tdb -1\n'
	path = 'treemon_maps.asm'
	if not output_to_local:
		path = '../data/wild/' + path
	with open(path, 'w') as f:
		f.write(out)

	# Fish
	out = 'time_group EQUS "0," ; use the nth TimeFishGroups entry\n\nfishgroup: MACRO\n;'
	out += ' chance, old rod, good rod, super rod\n\tdb \\1\n\tdw \\2, \\3, \\4\nENDM\n\n'
	out += 'FishGroups::\n; entries correspond to FISHGROUP_* constants\n\ttable_width FISHGROUP_DATA_LENGTH, FishGroups'
	for name in fishing_tables:
		out += f'\n\tfishgroup 50 percent + 1, .{name}_Old, .{name}_Good, .{name}_Super'
	out += '\n	assert_table_length NUM_FISHGROUPS'
	chances = ((' 70 percent + 1', ' 85 percent + 1', '100 percent'),
		(' 35 percent', ' 70 percent', ' 90 percent + 1', '100 percent'),
		(' 40 percent', ' 70 percent', ' 90 percent + 1', '100 percent'))
	for name in fishing_tables:
		out += f'\n\n.{name}_Old:'
		for i in range(3):
			if isinstance(fishing_tables[name][i], str):
				out += f'\n\tdb {chances[0][i]}, {fishing_tables[name][i]}'
			else:
				out += f'\n\tdb {chances[0][i]}, {fishing_tables[name][i][1]}, {fishing_tables[name][i][0]}'
		out += f'\n.{name}_Good:'
		for i in range(3,7):
			if isinstance(fishing_tables[name][i], str):
				out += f'\n\tdb {chances[1][i-3]}, {fishing_tables[name][i]}'
			else:
				out += f'\n\tdb {chances[1][i-3]}, {fishing_tables[name][i][1]}, {fishing_tables[name][i][0]}'
		out += f'\n.{name}_Super:'
		for i in range(7,11):
			if isinstance(fishing_tables[name][i], str):
				out += f'\n\tdb {chances[2][i-7]}, {fishing_tables[name][i]}'
			else:
				out += f'\n\tdb {chances[2][i-7]}, {fishing_tables[name][i][1]}, {fishing_tables[name][i][0]}'
	out += '\n\nTimeFishGroups::\n\t;  day              nite'
	for i, group in enumerate(fishing_time_groups):
		out += f'\n\tdb {group[1]}, {group[0]}, {group[3]}, {group[2]} ; ({i})'
	out += '\n'
	out += fish_group_names_asm(list(fishing_tables))
	path = 'fish.asm'
	if not output_to_local:
		path = '../data/wild/' + path
	with open(path, 'w') as f:
		f.write(out)

	with open('../constants/map_data_constants.asm') as f:
		data = f.read()
	out = '; FishGroups indexes (see data/wild/fish.asm)\n\tconst_def\n\tconst FISHGROUP_NONE\n'
	out += '\n'.join(f'\tconst FISHGROUP_{convert_data_name(name)}' for name in fishing_tables)
	out += '\nNUM_FISHGROUPS EQU const_value - 1'
	data = re.sub(r'; FishGroups indexes[\s\S]*NUM_FISHGROUPS EQU const_value - 1', out, data)
	path = 'map_data_constants.asm'
	if not output_to_local:
		path = '../constants/' + path
	with open(path, 'w') as f:
		f.write(data)

	with open('../data/maps/maps.asm') as f:
		data = f.read()
	for route in routes:
		name = route.title().replace('_', '')
		if name in ['WhirlIslandNw', 'WhirlIslandNe', 'WhirlIslandSw', 'WhirlIslandSe']:
			name = name[:-1] + name[-1].upper()
		if name not in data:
			print(f'Unknown route: {name}')
			continue
		pattern = rf'\tmap {name},([^\n]+)FISHGROUP_\w+'
		data = re.sub(pattern, rf'\tmap {name},\1FISHGROUP_{convert_data_name(routes[route]["fishing"])}', data)
		
	path = 'maps.asm'
	if not output_to_local:
		path = '../data/maps/' + path
	with open(path, 'w') as f:
		f.write(data)

	return routes



# Names shown in the Pokégear/Pokédex for each fishing group.
# Add an entry here when you add a new fishing group to the spreadsheet;
# groups not listed fall back to their name in capitals (max 9 characters).
FISH_GROUP_DISPLAY_NAMES = {
	'Shore': 'SHORE',
	'Ocean': 'OCEAN',
	'Lake': 'LAKE',
	'Pond': 'POND',
	'Dratini': 'DRATINI',
	'Qwilfish_Swarm': 'SWARM 1',
	'Remoraid_Swarm': 'SWARM 2',
	'Gyarados': 'GYARADOS',
	'Dratini_2': 'DRATINI 2',
	'WhirlIslands': 'WHIRL',
	'Qwilfish': 'QWILFISH',
	'Remoraid': 'REMORAID',
	'Qwilfish_NoSwarm': 'QWILFISH2',
}

# Extra fishing data the Pokégear/Pokédex need (FishGroups_Names, GetMapsFishGroup).
# Generated at the end of data/wild/fish.asm so the encounter screens keep building.
FISH_GROUP_HELPERS_ASM = """
GetFishGroupName:
 ; given fishing group num in 'a'
 ; return str ptr in 'de'
	dec a
	add a ; doubles the index since ptrs are 2 bytes
	ld hl, FishGroups_Names
	ld d, 0
	ld e, a
	add hl, de
	ld e, [hl]
	inc hl
	ld d, [hl]
	ret

GetMapsFishGroup::
	dec d ; map num
	dec e ; map group
	push de
	ld d, 0
	; 'e' is the map group
	ld hl, MapGroupPointers
	add hl, de ; since ptrs are 2 bytes, double the index
	add hl, de
	ld a, BANK(MapGroupPointers)
	call GetFarWord
	pop de
	ld a, d ; map num becomes the index, do the same as map group
	ld bc, MAP_LENGTH
	; hl is pointing to map group ptr
	call AddNTimes ;  Add bc * a to hl.
	; fish group is the very last byte in the entry
	ld bc, MAP_LENGTH - 1
	add hl, bc
	ld a, BANK(MapGroupPointers)
	call GetFarByte
	; ld a, [hl] ; fishing group
	cp FISHGROUP_NONE
	jr z, .fishgroup_none
	call GetFishGroupName
	; ptr to fishgroup name is in de
	ret
.fishgroup_none
	xor a
	ld d, a
	ld e, a
	ret

 ; GetNextMapName_FishGroup:
 ; given: Fish group
 ; given: page number + num already printed
 ; calculate the map number of next map entry with that fishing group
 ; get map name based on map index
 ; return: map name ptr in 'de'
"""

def fish_group_names_asm(group_names):
	out = '\nFishGroups_Names::\n\ttable_width 2, FishGroups_Names\n'
	for i in range(len(group_names)):
		out += f'\tdw Group{i+1}_Name\n'
	out += f'\tassert_table_length NUM_FISHGROUPS ; ({len(group_names)}, NONE is not included in the count)\n\n'
	for i, name in enumerate(group_names):
		display = FISH_GROUP_DISPLAY_NAMES.get(name)
		if display is None:
			display = name.upper().replace('_', ' ')[:9]
			print(f'Fishing group {name} has no Pokégear name; using "{display}" (edit FISH_GROUP_DISPLAY_NAMES to change it)')
		out += f'Group{i+1}_Name:\n\tdb " {display}@"\n'
		# keep the original notes on the two names that had to be shortened
		if name == 'Dratini_2':
			out += '\t; db " DRATINI 2@"\n'
		if name == 'Qwilfish_NoSwarm':
			out += '\t; db " QWILFISH 2@"\n'
	return out + FISH_GROUP_HELPERS_ASM


if __name__ == '__main__':
	main()
