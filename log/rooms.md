# Classrooms and headquarters rooms: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- academy.js builds the classroom floor on halls B, C and D: three glass-front classrooms and a gallery on each, with desks, chairs, pendants, a screen, a tool chest and a bench. The +X end of each gallery has a doorway to the stair landing. headquarters.js builds three floors on hall A: lounge, offices, boardroom, roof with helipad.
- The walk reads each floor's `walkable`, `obstacles` and `stop`, and the tests stand in all nine classrooms, so furniture that moves needs its `block` call moved with it.
- Chairs, tables and sofas are boxes. Ceilings are bare beams.

## 2026-12-25 16:57 · Real furniture in the offices and classrooms
- Done live with Kev, who said: any tool or car part must be 100% accurate, if not remove it; the couches and pool looked fake; the entire thing looks like a cartoon.
- Offices: leather sofas, lounge chairs, leather chairs at the tables, marble and steel tables, cabinets, books and live plants in place of the box furniture. Carpet tiles and acoustic panels in place of the dot grid and the bare slab. The made-up sector charts on the wall screens are gone.
- Classrooms: navy school chairs with chrome legs, plants and cabinets. The tool chests and the rack of tires are gone.

## 2026-12-25 17:32 · Kev's logo on the headquarters wall screens
- Done live with Kev, who sent his real logo and said to use it where it is needed. It comes from brand/ through api.stamp() and api.plate() (rule 13 in LANES.md). Checked in pictures from the stop and up close.
