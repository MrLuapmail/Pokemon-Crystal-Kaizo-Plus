	const_def
	const GEAR_WILD_WALK
	const GEAR_WILD_CAVE
	const GEAR_WILD_SURF
	const GEAR_WILD_OLD_ROD
	const GEAR_WILD_GOOD_ROD
	const GEAR_WILD_SUPER_ROD
	const GEAR_WILD_HEADBUTT_COMMON
	const GEAR_WILD_HEADBUTT_RARE
	const GEAR_WILD_ROCK_SMASH
	const GEAR_WILD_GRASS_SWARM
	const GEAR_WILD_OLD_ROD_SWARM
	const GEAR_WILD_GOOD_ROD_SWARM
	const GEAR_WILD_SUPER_ROD_SWARM
	const GEAR_WILD_CONTEST

GEAR_WILD_CAUGHT_TILE EQU $ba
GEAR_WILD_FLOOR_ARROW_TILE EQU $bb
GEAR_WILD_METHOD_ARROW_TILE EQU $bc

GEAR_WILD_FIRST_ROW EQU 5
GEAR_WILD_MAX_ROWS EQU 11

GearWildViewer::
	ld a, [wPokegearMapCursorLandmark]
	ld b, a
	ld hl, GearWildLandmarks
.find
	ld a, [hli]
	cp $ff
	jr z, .missing
	cp b
	jr z, .found
	inc hl
	inc hl
	jr .find
.missing
	and a
	ret
.found
	ld a, [hli]
	ld [wGearWildLandPtr], a
	ld a, [hl]
	ld [wGearWildLandPtr + 1], a
	xor a
	ld [wGearWildFloor], a
	ld [wGearWildMethod], a
	ld a, [wTimeOfDay]
	cp NUM_DAYTIMES
	jr c, .valid_time
	ld a, DAY_F
.valid_time
	ld [wGearWildTime], a
	call ClearBGPalettes
	call ClearSprites
	xor a
	ldh [hBGMapMode], a
	ld a, SCREEN_HEIGHT_PX
	ldh [hWY], a
	xor a
	ldh [hBGMapAddress], a
	ld a, HIGH(vBGMap0)
	ldh [hBGMapAddress + 1], a
	call LoadStandardFont
	ld de, FontBattleExtra + 14 tiles
	ld hl, vTiles2 tile "<LV>"
	lb bc, BANK(FontBattleExtra), 1
	call Get2bppViaHDMA
	; Load the existing wild-battle caught graphic into a skipped font tile.
	ld de, ExpBarGFX + 8 tiles
	ld b, BANK(ExpBarGFX)
	ldh a, [hCGB]
	and a
	jr z, .caught_gfx
	ld de, GearWildCaughtGFX
	ld b, BANK(GearWildCaughtGFX)
.caught_gfx
	ld hl, vTiles1 tile (GEAR_WILD_CAUGHT_TILE - $80)
	ld c, 1
	call Get2bppViaHDMA
	ld de, GearWildArrows
	ld hl, vTiles1 tile (GEAR_WILD_FLOOR_ARROW_TILE - $80)
	lb bc, BANK(GearWildArrows), 2
	call Get1bppViaHDMA
	; The standard font skips the custom percent glyph and blank tile.
	ld de, GearWildPercentGFX
	ld hl, vTiles1 tile $3f
	lb bc, BANK(GearWildPercentGFX), 1
	call Get1bppViaHDMA
	ld de, GearWildBlankGFX
	ld hl, vTiles2 tile $7f
	lb bc, BANK(GearWildBlankGFX), 1
	call Get1bppViaHDMA
	call ClearScreen
	ld b, SCGB_PARTY_MENU
	call GetSGBLayout
	call GearWildInitCaughtPalette
	call SetPalettes
.redraw
	call GearWildDraw
.input
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyPressed]
	bit B_BUTTON_F, a
	jp nz, .exit
	bit SELECT_F, a
	jr nz, .time
	bit D_RIGHT_F, a
	jr nz, .right
	bit D_LEFT_F, a
	jr nz, .left
	bit D_UP_F, a
	jp nz, .up
	bit D_DOWN_F, a
	jp nz, .down
	jr .input
.time
	call GearWildNavigationSound
	ld hl, wGearWildTime
	inc [hl]
	ld a, [hl]
	cp 3
	jr c, .redraw
	ld [hl], 0
	jr .redraw
.right
	call GearWildGetMethodCount
	cp 2
	jp c, .input
	call GearWildNavigationSound
	ld hl, wGearWildMethod
	inc [hl]
	call GearWildGetMethodCount
	cp [hl]
	jp nz, .redraw
	ld [hl], 0
	jp .redraw
.left
	call GearWildGetMethodCount
	cp 2
	jp c, .input
	call GearWildNavigationSound
	ld hl, wGearWildMethod
	ld a, [hl]
	and a
	jr nz, .dec_method
	call GearWildGetMethodCount
	ld [hl], a
.dec_method
	dec [hl]
	jp .redraw
.up
	call GearWildGetFloorCount
	cp 2
	jp c, .input
	call GearWildNavigationSound
	ld hl, wGearWildFloor
	ld a, [hl]
	and a
	jr nz, .dec_floor
	call GearWildGetFloorCount
	ld [hl], a
.dec_floor
	dec [hl]
	jr .floor_changed
.down
	call GearWildGetFloorCount
	cp 2
	jp c, .input
	call GearWildNavigationSound
	ld hl, wGearWildFloor
	inc [hl]
	call GearWildGetFloorCount
	cp [hl]
	jr nz, .floor_changed
	ld [hl], 0
.floor_changed
	xor a
	ld [wGearWildMethod], a
	jp .redraw
.exit
	call ClearBGPalettes
.release
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyDown]
	and B_BUTTON
	jr nz, .release
	scf
	ret

; Read the navigation limits from the encounter tables.
GearWildGetFloorCount:
	push hl
	ld a, [wGearWildLandPtr]
	ld l, a
	ld a, [wGearWildLandPtr + 1]
	ld h, a
	inc hl
	inc hl
	ld a, [hl]
	pop hl
	ret

GearWildGetMethodCount:
	push hl
	push de
	ld a, [wGearWildLandPtr]
	ld l, a
	ld a, [wGearWildLandPtr + 1]
	ld h, a
	inc hl
	inc hl
	inc hl
	ld a, [wGearWildFloor]
	add a
	ld e, a
	ld d, 0
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
	inc hl
	inc hl
	ld a, [hl]
	pop de
	pop hl
	ret

GearWildNavigationSound:
	ld de, SFX_READ_TEXT_2
	jp PlaySFX

GearWildDraw:
	call GearWildGetFloorCount
	ld hl, wGearWildFloor
	cp [hl]
	jr z, .reset_floor
	jr nc, .check_method
.reset_floor
	ld [hl], 0
	ld hl, wGearWildMethod
	ld [hl], 0
.check_method
	call GearWildGetMethodCount
	ld hl, wGearWildMethod
	cp [hl]
	jr z, .reset_method
	jr nc, .indices_ok
.reset_method
	ld [hl], 0
.indices_ok
	xor a
	ldh [hBGMapMode], a
	hlcoord 0, 0
	ld bc, SCREEN_WIDTH * SCREEN_HEIGHT
	ld a, " "
	call ByteFill
	ld a, [wGearWildLandPtr]
	ld l, a
	ld a, [wGearWildLandPtr + 1]
	ld h, a
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a
	push hl
	hlcoord 0, 0
	call PlaceString
	pop hl
	inc hl
	ld a, [wGearWildFloor]
	add a
	ld e, a
	ld d, 0
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a
	inc hl
	push hl
	call GearWildGetFloorCount
	cp 1
	jr z, .skip_area_name
	hlcoord 0, 2
	ld [hl], GEAR_WILD_FLOOR_ARROW_TILE
	inc hl
	push de
	ld de, GearWildFloorText
	call PlaceString
	pop de
	hlcoord 8, 2
	call PlaceString
.skip_area_name
	pop hl
	ld a, [wGearWildMethod]
	ld bc, 4
	call AddNTimes
	ld a, [hli]
	ld [wGearWildMethodType], a
	push hl
	ld hl, GearWildMethodNames
	call GearWildStringPointer
	hlcoord 1, 3
	call PlaceString
	call GearWildGetMethodCount
	cp 1
	jr z, .no_method_arrow
	hlcoord 0, 3
	ld [hl], GEAR_WILD_METHOD_ARROW_TILE
.no_method_arrow
	pop hl
	ld a, [hli]
	ld [wGearWildBank], a
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld a, [wGearWildMethodType]
	cp GEAR_WILD_SURF
	jr z, .water
	cp GEAR_WILD_GRASS_SWARM
	jr z, .grass
	cp GEAR_WILD_SURF
	jr c, .grass
	call GearWildIsFishing
	jr nc, .variable
	call GearWildReadByte
	ld e, a
	call GearWildReadByte
	ld h, a
	ld l, e
	jr .variable
.grass
	ld a, [wGearWildTime]
	ld bc, NUM_GRASSMON * 2
	call AddNTimes
	ld a, NUM_GRASSMON
	jr .count
.water
	ld a, NUM_WATERMON
	jr .count
.variable
	ld a, GEAR_WILD_MAX_ROWS
.count
	ld [wGearWildRowsLeft], a
	xor a
	ld [wGearWildPrevious], a
	ld a, GEAR_WILD_FIRST_ROW
	ld [wGearWildRow], a
.row
	call GearWildReadRow
	jp c, .footer
	ld a, [wGearWildSpecies]
	ld [wNamedObjectIndex], a
	push hl
	call GetPokemonName
	push de
	call GearWildRowCoord
	inc hl
	ld a, [wGearWildMethodType]
	cp GEAR_WILD_CONTEST
	jr z, .name_coord
	inc hl
.name_coord
	pop de
	call PlaceString
	ld a, [wGearWildSpecies]
	dec a
	call CheckCaughtMon
	jr z, .not_caught
	call GearWildRowCoord
	ld [hl], GEAR_WILD_CAUGHT_TILE
.not_caught
	call GearWildRowCoord
	ld de, 11
	add hl, de
	ld a, [wGearWildMethodType]
	cp GEAR_WILD_CONTEST
	jr z, .range
	inc hl
	ld [hl], "<LV>"
	inc hl
	ld de, wGearWildLevel
	lb bc, 1, 3
	call PrintNum
	jr .percent
.range
	ld de, wGearWildLevel
	lb bc, 1, 2
	call PrintNum
	call GearWildRowCoord
	ld de, 13
	add hl, de
	ld [hl], "-"
	inc hl
	ld de, wGearWildMaxLevel
	lb bc, 1, 2
	call PrintNum
.percent
	call GearWildRowCoord
	ld de, 16
	add hl, de
	ld de, wGearWildPercent
	lb bc, 1, 3
	call PrintNum
	call GearWildRowCoord
	ld de, 19
	add hl, de
	ld [hl], $bf
	pop hl
	push hl
	ld hl, wGearWildRow
	inc [hl]
	ld hl, wGearWildRowsLeft
	dec [hl]
	pop hl
	jp nz, .row
.footer
	hlcoord 10, 1
	ld de, GearWildTimeLabel
	call PlaceString
	ld a, [wGearWildTime]
	ld hl, GearWildTimeNames
	call GearWildStringPointer
	hlcoord 16, 1
	call PlaceString
	hlcoord 0, 17
	ld de, GearWildTimeText
	call PlaceString
	call GearWildColorCaughtTiles
	jp WaitBGMap2

GearWildReadByte:
	ld a, [wGearWildBank]
	call GetFarByte
	inc hl
	ret

GearWildIsFishing:
	cp GEAR_WILD_OLD_ROD
	jr c, .no
	cp GEAR_WILD_HEADBUTT_COMMON
	ret c
	cp GEAR_WILD_OLD_ROD_SWARM
	jr c, .no
	cp GEAR_WILD_CONTEST
	ret
.no
	and a
	ret

GearWildReadRow:
	ld a, [wGearWildMethodType]
	cp GEAR_WILD_SURF
	jr z, .wild
	cp GEAR_WILD_GRASS_SWARM
	jr z, .wild
	cp GEAR_WILD_SURF
	jr c, .wild
	call GearWildIsFishing
	jp c, .fish
	call GearWildReadByte
	cp $ff
	jr z, .end
	ld [wGearWildPercent], a
	call GearWildReadByte
	ld [wGearWildSpecies], a
	call GearWildReadByte
	ld [wGearWildLevel], a
	ld a, [wGearWildMethodType]
	cp GEAR_WILD_CONTEST
	jr nz, .ok
	call GearWildReadByte
	ld [wGearWildMaxLevel], a
.ok
	and a
	ret
.end
	scf
	ret
.wild
	call GearWildReadByte
	ld [wGearWildLevel], a
	call GearWildReadByte
	ld [wGearWildSpecies], a
	push hl
	ld hl, GrassMonProbTable
	ld a, [wGearWildMethodType]
	cp GEAR_WILD_SURF
	jr nz, .prob
	ld hl, WaterMonProbTable
.prob
	ld a, [wGearWildRow]
	sub GEAR_WILD_FIRST_ROW
	add a
	ld e, a
	ld d, 0
	add hl, de
	ld a, BANK(GrassMonProbTable)
	call GetFarByte
	ld b, a
	ld a, [wGearWildPrevious]
	ld c, a
	ld a, b
	ld [wGearWildPrevious], a
	sub c
	ld [wGearWildPercent], a
	pop hl
	and a
	ret
.fish
	; A threshold of $ff ends the rod table after this slot.
	ld a, [wGearWildRow]
	cp GEAR_WILD_FIRST_ROW
	jr z, .threshold
	ld a, [wGearWildPrevious]
	and a
	jp z, .end
.threshold
	call GearWildReadByte
	inc a
	ld b, a
	ld a, [wGearWildPrevious]
	ld c, a
	ld a, b
	ld [wGearWildPrevious], a
	sub c
	; Round the probability out of 256 to a percentage.
	push hl
	ld e, a
	ld d, 0
	and a
	jr nz, .multiply
	inc d
.multiply
	ld hl, 128
	ld b, 100
.loop
	add hl, de
	dec b
	jr nz, .loop
	ld a, h
	ld [wGearWildPercent], a
	pop hl
	call GearWildReadByte
	ld [wGearWildSpecies], a
	call GearWildReadByte
	ld [wGearWildLevel], a
	ld a, [wGearWildSpecies]
	and a
	ret nz
	push hl
	ld hl, TimeFishGroups
	ld a, [wGearWildLevel]
	ld bc, 4
	call AddNTimes
	ld a, [wGearWildTime]
	cp 2
	jr nz, .time
	inc hl
	inc hl
.time
	call GearWildReadByte
	ld [wGearWildSpecies], a
	call GearWildReadByte
	ld [wGearWildLevel], a
	pop hl
	and a
	ret

GearWildInitCaughtPalette:
	ldh a, [hCGB]
	and a
	ret z
	ld hl, GearWildCaughtPalette
	ld de, wBGPals1 palette 6
	ld bc, 1 palettes
	ld a, BANK(wBGPals1)
	jp FarCopyWRAM

GearWildColorCaughtTiles:
	ldh a, [hCGB]
	and a
	ret z
	; Use a fixed palette for the caught icon column.
	ld hl, wAttrmap
	ld bc, SCREEN_WIDTH * SCREEN_HEIGHT
	xor a
	call ByteFill
	hlcoord 0, GEAR_WILD_FIRST_ROW, wAttrmap
	ld de, SCREEN_WIDTH
	ld b, GEAR_WILD_MAX_ROWS
.loop
	ld [hl], 6
	add hl, de
	dec b
	jr nz, .loop
	ret

GearWildRowCoord:
	hlcoord 0, 0
	ld a, [wGearWildRow]
	ld bc, SCREEN_WIDTH
	jp AddNTimes

GearWildStringPointer:
	add a
	ld e, a
	ld d, 0
	add hl, de
	ld a, [hli]
	ld d, [hl]
	ld e, a
	ret

GearWildMethodNames:
	dw .walk, .cave, .surf
	dw .old, .good, .super
	dw .common, .rare, .rock
	dw .swarm, .swarmold, .swarmgood, .swarmsuper
	dw .contest
.walk:
	db "WALKING@"
.cave:
	db "CAVE@"
.surf:
	db "SURFING@"
.old:
	db "OLD ROD@"
.good:
	db "GOOD ROD@"
.super:
	db "SUPER ROD@"
.common:
	db "HEADBUTT COMMON@"
.rare:
	db "HEADBUTT RARE@"
.rock:
	db "ROCK SMASH@"
.swarm:
	db "GRASS SWARM@"
.swarmold:
	db "OLD ROD SWARM@"
.swarmgood:
	db "GOOD ROD SWARM@"
.swarmsuper:
	db "SUPER ROD SWARM@"
.contest:
	db "BUG CONTEST@"
GearWildTimeNames:
	dw .morn, .day, .nite
.morn:
	db "MORN@"
.day:
	db "DAY@"
.nite:
	db "NITE@"
GearWildFloorText:
	db "FLOOR:@"
GearWildTimeLabel:
	db "TIME:@"
GearWildTimeText:
	db "SEL: TIME  B: BACK@"

GearWildArrows:
	db $18, $3c, $7e, $00, $00, $7e, $3c, $18
	db $00, $24, $66, $e7, $e7, $66, $24, $00
GearWildPercentGFX:
	db $00, $62, $64, $08, $10, $26, $46, $00
GearWildBlankGFX:
	ds LEN_1BPP_TILE, 0

; CGB version of the battle caught icon, retaining its silhouette.
GearWildCaughtGFX:
	db $00, $00
	db $78, $78
	db $dc, $84
	db $fc, $ec
	db $84, $84
	db $84, $84
	db $78, $78
	db $00, $00
GearWildCaughtPalette:
	RGB 31, 31, 31
	RGB 31, 05, 05
	RGB 20, 20, 20
	RGB 00, 00, 00
