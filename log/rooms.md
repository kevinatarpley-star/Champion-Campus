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

## 2026-12-25 22:15 · The landing pad is marked like a real one and stands empty
- Kev: any tool or car part 100% accurate, if not remove it. The helicopter on the roof was invented, so it is gone.
- The pad follows FAA AC 150/5390-2D: solid white edge line 12 in wide (4.4, figure 4-5), yellow touchdown circle with an 18 in line (4.4.2), H 10 ft by 6 ft 8 in (figure 4-2), green edge lights no more than 2 in high (4.13, 2.8.6.8), and the wind cone every pad needs (2.14): size 1, 8 ft long and 18 in at the mouth, stiff for the first three eighths, plain orange (AC 150/5345-27F, 3.2 and 3.3).
- Not settled: the width of the bars of the H is only in the drawing, which could not be read here; they are 0.4 m. The box with the weight limit is left out, because it would need numbers nobody has given. The circular asks for no fixed rail beside a pad; the glass rail stays, because visitors walk here.
- The roof is a poured concrete deck (mats/scans/concrete.jpg) cut into bays that line up with the rail posts.

## 2026-12-25 01:03 · Classroom ceilings and wall light
- academy.js: a lighter ceiling that takes the light, and hardly any painted glow on the walls: the measured light does it.

## 2026-12-26 02:24 · Classroom floors: polished concrete
- Done live with Kev ("Does this look real to you?"): the campus has to hold from arm's length on his iPhone.
- The drawn floor with its green cast is gone. api.slabs, joints every 3.9 m, sealed.

## 2026-12-26 03:00 · Joints in the fascias
- Headquarters and the classroom floors are clad in sheets, with joints (clad() in studio.js).

## 2026-12-26 08:39 · The roof lettering of the south building reads the right way up
- Done live with Kev ("Does this look real to you?").
- academy.js: from the air, the first picture of the site, SERVICE ADVISOR TRAINING stood on its head on the roof nearest to the visitor. Turned round.

## 2026-12-26 13:35 · Desks and chairs stand on the floor
- Done live with Kev ("Does this look real to you?").
- academy.js: next to a traced picture of the same room the desks, chairs, sofas and cabinets seemed to float. Each has a soft shadow under it now, darkest at the foot.
- A thread of sun, one dot wide, ran along the foot of the rear wall. Shadows are drawn from the far side of a thing, and the far side of that wall is the wall one sees. A core inside the wall stops it.
