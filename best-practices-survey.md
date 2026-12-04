# Best-practices survey, 2026-12-03

Source: your own typed messages in 364 workshop sessions, 2026-11-04 to 2026-12-04 (441 KB, read by four readers), plus the agent's private memory for this repo and `RUNBOOK.md`. 13 quotes spot-checked against the transcripts: all verbatim. Quotes are trimmed with "…".

## 1. Entries the doc lacks, by feature

Sessions = how many separate sessions raised it. Kind: **here** (a print or gauge in this shop), **borrowed** (trade knowledge you cited), **taste** (your preference, a default to weigh).

| Entry | Sessions | Kind | Your words (date) |
|---|---|---|---|
| **Cable-tie points** | 14 | here | "The cable tie mount points that have worked best are raised, curved underneath to help guide the tie around the bend…" (11-24) · "should not use V arches… slits, staples, or perhaps gentle curves" (11-25) · tie direction follows the cord (11-14) · 12 mm slit for 0.47" ties (11-25) · "doesn't cut all the way through a wall" (11-18) · "I just want the slits as they are, with a roundover" (11-25) |
| **Bridges and flat overhangs** | 6 | here | "it sorta works to do short flat bridges, but they almost always have little problems" (11-20) · slowing the print did not stop the droop (11-20) · "small circular arches are ok… I like hexagons over teardrops" (11-20) · "we had gussets and that definitely worked" (11-20) · a one-line skin under holes, removed with a deburring tool (11-19) |
| **Breakaway supports** | 11 | here + borrowed | "teeny tiny fins that come out at a 45 degree angle, basically corbels" (12-02) · "A single breakaway fin… better than many fins. ~0.5mm away from the part, with small ribs" (12-03) · "we probably needed to go for ~1mm instead of a half" (12-03) · fins "turned into a little spaghetti" (12-03) · fins need breaks for airflow (11-18) · "gussets are supperior" (11-19) |
| **Fillets and soft edges** | 16 | taste + here | "filet in the walls are desirable almost everywhere… Sometimes wall length can be further reduced with good filets" (11-19) · "buttress looks too extreme, why not just a good filet at the bottom?" (11-26) · square inside a rounded outside corner left the corner "clipped an open" (11-29) · round "any hard exterior edges that I might come into contact with" (12-02) |
| **Lead-in chamfers** | 4 | taste | spigot chamfer (11-29) · TM display cutout "to help with fitment… differences in boards" (11-25) · "a very, very slight chamfer/filet on the inside of the lips" to add friction (12-03) |
| **Printed holes and screws** | 9 | here | M2 at 2.2 would not pass even reamed (11-19) · M3 too small (11-13, 11-20) · but "too big for m2.5 and self-tapping… a little loose for m3" (11-21) and PETG "usually coming out a little big" (11-24) · ASA-CF boss "popped… off the floor" under an M3 (11-29) · bosses short, insert-height only (11-13, 11-18) · blind holes with 1–2 floor layers so nothing pokes through (11-29) |
| **Snap lids and clips** | 8 | here | tabs "graze the side walls… could easily slide off in the long direction" (11-24) · needs a stop at each end (11-25) · bottom lip "too 'timid'" (11-25) · tabs broke at the root; fillet them (11-25) · OLED clips "EXTREMELY flimsy… need a proper backing" (11-26) · "borrowing from existing, proven clip designs" (11-11) · two long tabs plus an end stop, for engine-room vibration (11-24) |
| **Walls and plates** | 8 | taste | "2.5mm plates are pretty damn stiff in petg" (11-13) · "3mm MAX. 2.5 for most of the flanges" (11-19) · "1.5mm or 2.mm is thick enough" (12-03) · hollowing "almost always better left to the 3d printing parameters" (11-14) · strength comes last (11-13) |
| **Mounting boards** | 7 | taste + here | "A seat is also nice… when getting a good fit and finish" (11-23) · standoffs clear the solder and pins under a board (11-11, 11-13) · a cradle stops a one-screw board turning (11-13) · modules come out without unscrewing the lid; F/F standoffs (11-13, 11-20) |
| **Holding stock parts** | 4 | taste | friction fit over set screws or CA glue (12-01, 11-21) · "NO cutting of brush bristles… that kind of design is BEAUTIFUL!" (12-01) · copy a proven original's profile conservatively (11-26) |
| **Marine** | 6 | borrowed + here | 316 is the gold standard, and even 316 corrodes in a bilge (11-24) · watertight PETG "failed miserably, even with fairly low water pressures" (11-17) · a printed Stevenson screen, no gaskets (11-17) · drain where water could pool (11-18) · potting changes the case (11-20) · no solder on field joints (11-13) |
| **Brims** | 2 | here | none inside a tight S curve; a painted-on brim (12-04) · a brim that failed to stick ended the print (11-22) |
| **Measuring** | 3 | borrowed | "I do not trust caliper readings of the holes themselves" unless edge to edge (11-17) · "I trust the outside dimensions more" (11-19) · a gauge needs square sides so it can be callipered (11-17) |
| **Form** | 10 | taste | "Smooth. Organic. Nice curves." (12-01) · no floating cantilevers (11-26) · flush where it can be (11-25) · no unjustified contours or lips (11-17) · "shield volcano, rather than a cinder cone" (11-24) · no domes (12-01) |

## 2. Where the record disagrees with itself

Named, not settled. Each needs your word or a gauge.

| Mismatch | One side | Other side |
|---|---|---|
| Hole size | holes print small (M2, M3: 11-13, 11-19, 11-20) | holes print big (self-tap 11-21, PETG 11-24) — perhaps material, perhaps hole type |
| 45° tilt | "deformed holes and a wonky top" (11-11) | "useful for strength" (12-03) |
| Gussets vs fins | "gussets are supperior" (11-19) | "Fins are probably going to work the best" (11-20) |
| Material | PETG default (11-19) | ASA "for now" (12-01, memory) |

## 3. Standing rules that read as knowledge

Four homes hold practice today. Five candidates to move, with the rule left standing and a pointer to the knowledge:

| Now | Text | Proposal |
|---|---|---|
| RUNBOOK, Breakaway fins | Already headed "Heuristics for the print stage, not rules" | Move whole into the doc, under Breakaway supports |
| AGENTS, soft edges | "A downward-facing edge takes a 45° chamfer, since a fillet goes flat at its foot" | Move; keep the rule to offer, never add unasked |
| AGENTS, standing on a foot | "about 2.5 times its foot's mean width" | Move the number; keep the warning |
| AGENTS, inside corners | "the inside radius is the outside radius less the wall" | Move the geometry; keep "check the seams" |
| AGENTS, cable ties | slit, staple or curve; no V; edges rounded | Keep as rule (said as one, 11-25); put the 14 sessions of why in the doc |
| Agent memory, 14 design files | walls, holes, hexagons, print economy, stock parts, marine, DIN clip, dovetail bevel… | Move the knowledge into the doc; another model or agent can't read the memory. Memory keeps a pointer |

## 4. Steps

1. **Add the recurring entries** (cable ties, bridges, supports, fillets, holes and screws, snap lids, walls, boards, marine), each in the dovetail entry's form: trade, practice, source, "Seen here". All pencil, except where a print was talked over. One PR, reviewed by another model, as #16 was.
2. **Move the knowledge out of the rules** (section 3). A governing change, so its own PR and session.
3. **Slim the memory files** to pointers once step 1 has landed.
