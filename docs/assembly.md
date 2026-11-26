# Складання та монтаж / Assembly guide

**[Українська](#українська) · [English](#english)**

---

## Українська

### Комплект поставки

Склад елементів і їхні маси — у [elements.md](elements.md).

| Група | Склад |
|---|---|
| Панелі каркаса `FRAME_*` (26 шт.) | зварні рами з труби 60×40×3: стіни FR (фасад), BK (задня), LT (ліва), RT (права), дах RF, підлога FL (з привареним листом 5 мм) |
| Рами фасок `CORNER_T1…T4` | трикутні рами (вус 60°), до кожної приварено 6 кутиків 50×50×5 |
| Листи обшивки `SHEET_*` | лист 5 мм, лазерний розкрій, з отворами Ø11 |
| Прогони `GIRDER_floor`, `GIRDER_roof` | труба 100×60×4 |
| Колона `COLUMN` | труба 80×80×4 з пластинами 200×200×10 (зварна) |
| Опорні кутики `SEAT_L/R` | 80×80×8, опори прогону даху |
| Двері `DOOR_LEAF`, люк `HATCH_COVER` | зварні полотна (рама + лист), заповнювач |
| Петлі `HINGE_*_W / _L`, осі `PIN_*` | половини петель на стіні та на полотні, осі Ø16 |
| Запори `LATCH_*_OUT / _IN` | зовнішній вузол (вісь + важіль + пластина), внутрішній вузол (пластина + язик + втулка + важіль) |
| Заповнювач, пінофол, профнастил | `INFILL_*`, `FOAM_*`, `PROF_*`, з вирізами Ø30 під гайки |
| Лавки `BENCH_L/R` | зварний каркас із труби 40×40×2 і 4 дошки 80×28 |
| Кріплення | болти М10 8.8, гайки DIN 985, шайби ISO 7089 — див. нижче |

Найважчий елемент — полотно дверей (85 кг). Панель стіни разом із листом — близько 70 кг. Усі елементи проходять у дверний проріз шириною від 800 мм.

### Кріплення

Усі отвори під болти — наскрізні Ø11. Комплект: болт ISO 4017/4014 М10 8.8, самоконтровна гайка DIN 985, 2 шайби ISO 7089. Затягування щільне, ≈ 45 Н·м, без попереднього напруження.

| Болт | К-сть | Де |
|---|---:|---|
| М10×90 | 294 | лист обшивки + труба (202); лист рами фаски (36); кутик рами фаски (24); петлі (24); опорний кутик — стіна (4); колона — прогон підлоги (4) |
| М10×100 | 90 | стик двох сусідніх панелей (2 труби по 40 мм) |
| М10×130 | 107 | стики крізь 2 труби й лист: кути стін, стіна — дах (67); лист обшивки (40) |
| М10×200 | 44 | прогон підлоги між панелями підлоги; прогон даху + балка даху (+ опорний кутик / пластина колони) |

Координати, довжину пакета та склад кожного болта наведено в `models/bolts/bolts_list_*.csv`.

Де пакет впирається в обшивку, болт проходить і крізь лист: головка зовні, гайка всередині. Головки виступають за габарит на 6,4 мм, петлі, ручки й запори — на 37–70 мм. Під нижньою пластиною колони в листі підлоги є 4 вирізи Ø26 під головки болтів.

### Інструмент

- ключі на 16 мм: накидний і торцевий з подовжувачем;
- динамометричний ключ на 40–50 Н·м;
- монтажна оправка Ø10 для суміщення отворів;
- струбцини (4 шт.);
- ніж для вирізів у заповнювачі;
- драбина.

### Порядок монтажу

1. **Підлога.** Розкласти панелі підлоги (лист приварений до рами), між ними — прогон підлоги. Стягнути наскрізними болтами М10×200 крізь 3 труби.
2. **Стіни.**
   - Раму кожної стіни покласти й заздалегідь поставити на неї її лист обшивки. На цьому кроці ставляться лише болти, що проходять крізь лист і цю раму.
   - Підняти панель із листом (≈ 70 кг, 2 людини) і поставити на місце.
   - Стягнути стики із сусідніми панелями та з підлогою наскрізними болтами. Частина болтів проходить крізь край листа сусідньої панелі.
3. **Прогон даху.** Опорні кутики — на бічні стіни (по 2 болти в стійки), прогон даху — на кутики, колона — між прогонами.
4. **Дах.** Панелі даху ставляться так само: рама з листом. Потім болти стіна — дах і прогон — дах (крізь лист, головка зверху).
5. **Рами фасок.** Встановити 4 рами з привареними кутиками. Кожен кутик кріпиться болтом М10×90 крізь лист стіни або даху, діагональ і полицю кутика.
6. **Двері та люк.**
   - Половини петель на стіні: 2 болти М10×90 крізь пластину, лист і крайню стійку сусідньої панелі.
   - Половини петель на полотні: 2 болти М10×90 крізь пластину, лист полотна й трубу рами полотна.
   - Навісити полотно, вставити осі Ø16 зверху й законтрити шплінтом знизу.
   - Запори: зовнішній вузол вставити ззовні, внутрішній надіти зсередини й закріпити штифтом/болтом М8 крізь вісь. Перевірити, що язик заходить за відповідну планку на стійці прорізу.
   - Люк складається так само: 3 петлі по 6 млинців, 1 запор.
7. **Внутрішнє оздоблення.** Заповнювач 50 мм (вирізи під гайки вже в розкрої), пінофол 5 мм, профнастил С20 ребрами вертикально (вирізи Ø30 за місцем гайок).
8. **Лавки.** Поставити вздовж бічних стін (сидіння на висоті 473 мм). Під люком лавка слугує сходинкою.

### Перевірка після монтажу

- Усі болти затягнуті, над кожною гайкою DIN 985 є 1–2 витки різьби.
- Двері та люк відчиняються на 90° і більше без зачіпань і щільно прилягають до стійок по всьому контуру.
- У зачиненому положенні язики запорів стоять за відповідними планками; важелі повертаються з обох боків.
- Наскрізних щілин в обшивці немає: отвори запорів закриті захисними пластинами, отвори в листах зайняті болтами.

### Люк зліва або справа

Люк ставиться в ліву (`models/elements_hatch_left`) або праву (`models/elements_hatch_right`) бічну стіну. Відрізняються лише панель із прорізом і сусідні панелі бічних стін; решта елементів однакова.

### Виготовлення

- **Труби** — лазерний труборіз за файлами `models/laser_tubes_*`:
  - кожна унікальна труба у власних координатах: X — вісь, Y — ширина 40 (±20), Z — висота 60, 0 — сторона листа;
  - `cut_list.csv` — тип, довжина, кути торців, кількість, де стоїть;
  - `holes_table.csv` — координати отворів.
- **Листи** — лазер, контури в [drawings/frame_and_cutting.dxf](drawings/frame_and_cutting.dxf). Шар `PETLI` — контур «млинця» петлі (66×32, R16, отвір Ø16,5).
- **Зварювання.** Панелі зварюють у кондукторі встик, із нульовим зазором: після лазера торці сходяться точно.
- **Фарбування.** Лист — порошкове фарбування, каркас — ґрунт.

Креслення A3 (11 листів): [drawings/drawings_A3.pdf](drawings/drawings_A3.pdf).

---

## English

### Kit contents

Element list with masses: [elements.md](elements.md).

| Group | Contents |
|---|---|
| Frame panels `FRAME_*` (26) | welded frames of 60×40×3 tube: walls FR (front), BK (back), LT (left), RT (right), roof RF, floor FL (with welded 5 mm plate) |
| Chamfer frames `CORNER_T1…T4` | triangular frames (60° mitres), each with 6 welded 50×50×5 angles |
| Skin plates `SHEET_*` | 5 mm plate, laser-cut, with Ø11 holes |
| Girders `GIRDER_floor`, `GIRDER_roof` | 100×60×4 tube |
| Column `COLUMN` | 80×80×4 tube with 200×200×10 plates (welded) |
| Support angles `SEAT_L/R` | 80×80×8, supports of the roof girder |
| Door `DOOR_LEAF`, hatch `HATCH_COVER` | welded leaves (frame + plate), infill |
| Hinges `HINGE_*_W / _L`, pins `PIN_*` | wall-side and leaf-side hinge halves, Ø16 pins |
| Latches `LATCH_*_OUT / _IN` | outer unit (spindle + lever + plate), inner unit (plate + tongue + hub + lever) |
| Infill, insulation, lining | `INFILL_*`, `FOAM_*`, `PROF_*`, with Ø30 cut-outs for nuts |
| Benches `BENCH_L/R` | welded frame of 40×40×2 tube and 4 boards 80×28 |
| Fasteners | M10 8.8 bolts, DIN 985 nuts, ISO 7089 washers — see below |

The heaviest part is the door leaf (85 kg). A wall panel with its plate weighs about 70 kg. Every part fits through a door opening of 800 mm or wider.

### Fasteners

All bolt holes are Ø11 through holes. Kit: ISO 4017/4014 M10 8.8 bolt, DIN 985 self-locking nut, 2 ISO 7089 washers. Snug tightening, ≈ 45 N·m, no preload.

| Bolt | Qty | Where |
|---|---:|---|
| M10×90 | 294 | skin plate + tube (202); chamfer frame plate (36); chamfer angle (24); hinges (24); support angle — wall (4); column — floor girder (4) |
| M10×100 | 90 | joint of two adjacent panels (2 tubes × 40 mm) |
| M10×130 | 107 | joints through 2 tubes and plate: wall corners, wall — roof (67); skin plate (40) |
| M10×200 | 44 | floor girder between floor panels; roof girder + roof beam (+ support angle / column plate) |

Coordinates, grip length and stack of every bolt are listed in `models/bolts/bolts_list_*.csv`.

Where the stack reaches the skin, the bolt also passes through the plate: head outside, nut inside. Bolt heads protrude 6.4 mm beyond the outer envelope; hinges, handles and latches protrude 37–70 mm. Under the column base plate, the floor plate has 4 Ø26 cut-outs for the bolt heads.

### Tools

- 16 mm wrenches: ring spanner and socket with extension;
- torque wrench, 40–50 N·m;
- Ø10 drift pin to align holes;
- clamps (4 pcs);
- knife for infill cut-outs;
- step ladder.

### Assembly sequence

1. **Floor.** Lay out the floor panels (plate welded to the frame) with the floor girder between them. Through-bolt with M10×200 bolts through 3 tubes.
2. **Walls.**
   - Lay each wall frame flat and fit its skin plate first. At this step install only the bolts that pass through that plate and that frame.
   - Lift the panel with its plate (≈ 70 kg, 2 people) into position.
   - Through-bolt the joints to neighbouring panels and to the floor. Some bolts pass through the edge of the neighbouring panel's plate.
3. **Roof girder.** Support angles onto the side walls (2 bolts into the posts each), roof girder onto the angles, column between the girders.
4. **Roof.** Roof panels go in the same way: frame with plate. Then install the wall — roof and girder — roof bolts (through the plate, head on top).
5. **Chamfer frames.** Install the 4 frames with their welded angles. Each angle is fixed with an M10×90 bolt through the wall or roof plate, the diagonal and the angle leg.
6. **Door and hatch.**
   - Wall-side hinge halves: 2 M10×90 bolts through the hinge plate, skin plate and the end post of the neighbouring panel.
   - Leaf-side hinge halves: 2 M10×90 bolts through the hinge plate, leaf plate and leaf frame tube.
   - Hang the leaf, insert the Ø16 pins from the top and secure with cotter pins at the bottom.
   - Latches: insert the outer unit from outside, fit the inner unit from inside and lock it to the spindle with an M8 pin/bolt. Check that the tongue engages behind the strike plate on the door post.
   - The hatch is assembled the same way: 3 hinges of 6 pancakes, 1 latch.
7. **Interior finish.** 50 mm infill (nut cut-outs are already in the cutting pattern), 5 mm foil insulation, corrugated lining with ribs vertical (Ø30 cut-outs at the nuts).
8. **Benches.** Place along the side walls (seat height 473 mm). Under the hatch the bench serves as a step.

### Final checks

- All bolts are tight, with 1–2 threads showing above each DIN 985 nut.
- Door and hatch open to 90° or more without rubbing and seal against the posts all round.
- When closed, the latch tongues sit behind the strike plates; the levers turn from both sides.
- No through gaps in the skin: latch holes are covered by the cover plates, plate holes are filled by bolts.

### Hatch left or right

The hatch goes into the left (`models/elements_hatch_left`) or right (`models/elements_hatch_right`) side wall. Only the panel with the opening and its neighbouring side-wall panels differ; all other parts are identical.

### Manufacturing

- **Tubes** — laser tube cutter, files in `models/laser_tubes_*`:
  - every unique tube in its own coordinates: X along the axis, Y width 40 (±20), Z height 60, 0 = plate side;
  - `cut_list.csv` — type, length, end angles, quantity, location;
  - `holes_table.csv` — hole coordinates.
- **Plates** — laser cutting, outlines in [drawings/frame_and_cutting.dxf](drawings/frame_and_cutting.dxf). Layer `PETLI` holds the hinge pancake outline (66×32, R16, Ø16.5 hole).
- **Welding.** Panels are butt-welded in a jig with zero gap: after laser cutting the tube ends mate precisely.
- **Coating.** Plates are powder-coated, the frame is primed.

A3 drawings (11 sheets, in Ukrainian): [drawings/drawings_A3.pdf](drawings/drawings_A3.pdf).
