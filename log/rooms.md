# Classrooms and headquarters rooms: lane log

## 2026-12-24 · Where this lane stands (written when the ten lanes were set up)
- academy.js builds the classroom floor on halls B, C and D: three glass-front classrooms and a gallery on each, with desks, chairs, pendants, a screen, a tool chest and a bench. The +X end of each gallery has a doorway to the stair landing. headquarters.js builds three floors on hall A: lounge, offices, boardroom, roof with helipad.
- The walk reads each floor's `walkable`, `obstacles` and `stop`, and the tests stand in all nine classrooms, so furniture that moves needs its `block` call moved with it.
- Chairs, tables and sofas are boxes. Ceilings are bare beams.
