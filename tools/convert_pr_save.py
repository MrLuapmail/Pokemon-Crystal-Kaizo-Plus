#!/usr/bin/env python3
"""Convert a save from the first Berry Pocket version, so that it works after
the pocket was moved back into unused space (same positions as regular CK+).

Usage:  python3 tools/convert_pr_save.py old.sav new.sav

The old save is not changed.
"""
import os, sys

# File positions of both copies of the save: (bank, game data, checksum, first and last check value)
MAIN   = (0x2000, 0x2009, 0x2D09, 0x2008, 0x2D0B)
BACKUP = (0x0000, 0x1209, 0x1F09, 0x1208, 0x1F0B)
# Positions inside the old game data
MAP_OBJECTS, BERRIES, BERRIES_END, SIZE = 635, 1102, 1138, 2934


def is_valid(data, copy, shift=0):
	_, start, checksum, check1, check2 = copy
	total = sum(data[start:start + SIZE + shift]) & 0xFFFF
	return (data[check1] == 99 and data[check2 + shift] == 127
		and data[checksum + shift] | data[checksum + shift + 1] << 8 == total)


def convert(data, copy):
	bank, start, checksum, _, _ = copy
	old = data[start:start + SIZE]
	new = (old[:MAP_OBJECTS] + old[BERRIES:BERRIES_END] + bytes(4)
		+ old[MAP_OBJECTS:BERRIES] + old[BERRIES_END:])
	# everything after the game data moves 4 bytes later, up to the end of the bank
	end = bank + 0x2000
	data[start:end] = new + data[start + SIZE:end - 4]
	total = sum(new) & 0xFFFF
	data[checksum + 4:checksum + 6] = bytes((total & 0xFF, total >> 8))


def main():
	if len(sys.argv) != 3:
		sys.exit(__doc__)
	source, target = sys.argv[1:]
	if os.path.exists(target):
		sys.exit(f'{target} already exists. Pick another name.')
	with open(source, 'rb') as f:
		data = bytearray(f.read())
	if len(data) < 0x8000:
		sys.exit(f"{source} isn't a Crystal save file.")
	if is_valid(data, MAIN, 4):
		sys.exit(f'{source} already has the regular CK+ layout. Nothing to do.')
	if not is_valid(data, MAIN):
		sys.exit(f"{source} isn't a complete save from the first Berry Pocket version.")
	has_backup = is_valid(data, BACKUP)
	convert(data, MAIN)
	if has_backup:
		convert(data, BACKUP)
	with open(target, 'wb') as f:
		f.write(data)
	print(f'Converted {source} -> {target}')


if __name__ == '__main__':
	main()
