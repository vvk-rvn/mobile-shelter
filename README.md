# Мобільне укриття / Mobile Shelter

![Загальний вигляд / General view](renders/01_outside_front_left.png)

**[Українська](#українська) · [English](#english)**

---

## Українська

Мобільне укриття — розбірна сталева захисна конструкція для житлових, офісних та інших приміщень. Вона створює зону безпеки для людей у разі обвалу перекриттів та дії вибухової хвилі.

Усі частини проходять у стандартні двері, тому укриття заносять частинами й збирають усередині приміщення на болтах, без зварювання на місці. Найважчий елемент — полотно дверей, 85 кг.

- **Конструкція.** Каркас — профільна труба 60×40×3 з лазерним розкроєм. Ззовні — сталевий лист 5 мм, усередині — заповнювач 50 мм, пінофол і профнастил. Дах підсилений центральною колоною та прогонами.
- **Розміри та місткість.** Габарити 2000×2300×2150 мм, маса близько 2 т. Розраховано на 6 осіб сидячи (0,6 м² на особу за ДБН В.2.2-5:2023).
- **Навантаження.** Теоретично дах витримує рівномірне навантаження до 57 кПа (≈ 5,8 т/м²). Це відповідає раптовому завалу висотою ≈ 1,8 м або падінню плити 500 кг/м² з висоти 0,5 м.

Розрахунок оціночний і потребує підтвердження розрахунком МСЕ та натурними випробуваннями.

### Основні характеристики

| Параметр | Значення |
|---|---|
| Зовнішні габарити | 2000 × 2300 × 2150 мм |
| Форма | паралелепіпед із потрійними фасками 4 верхніх вершин (катет 400 мм); дах — восьмикутник |
| Внутрішній простір | ≈ 1,8 × 2,1 м, висота ≈ 2,0 м; 2 лавки вздовж бічних стін |
| Місткість | 6 осіб сидячи (0,6 м² на особу, ДБН В.2.2-5:2023) |
| Каркас | профільна труба 60×40×3 (60 мм — поперек стіни), 233 труби, 104 типи |
| Обшивка | лист 5 мм зовні; всередині заповнювач 50 мм, пінофол 5 мм, профнастил С20 0,45 (ребра вертикально) |
| Підсилення даху | центральна колона 80×80×4, прогони 100×60×4 (підлога й дах) |
| Двері | проріз 720 × 1900, полотно відчиняється назовні, 3 петлі, 2 запори з ручками з обох боків |
| Аварійний люк | 500 × 600 (поріг 452 мм), ставиться в ліву або праву стіну |
| З'єднання | панелі зварні (лазерний розкрій труб, зварювання встик); між елементами — болти М10 8.8, лише наскрізні отвори Ø11 |
| Зварних елементів / деталей у складанні | 33 / 137 |
| Маса | ≈ 2,02 т (з лавками) |
| Собівартість (оцінка: ручна праця, аутсорс лазера) | ≈ 278 тис. грн (≈ $6,2 тис.) без ПДВ і доставки |

### Розрахунковий захист (оцінка)

| Дія | Результат |
|---|---|
| Граничне рівномірне навантаження на дах | **57 кПа** (визначають балки даху) |
| Раптовий завал (γ = 16 кН/м³, Kд = 2) | ≈ **1,8 м** |
| Падіння плити 500 кг/м² з 0,5 м | залишковий прогин ≈ 47 мм (допуск 150 мм) |
| Прогон даху / лист даху / колона | 68 / 144 / 153 кПа |
| Стіна при ударній хвилі (імпульс 100 кПа·мс, умовно) | прогин ≈ 7 мм |

Методика й усі проміжні величини — у [docs/calculation.md](docs/calculation.md) і таблиці [calc/loads_and_cost.xlsx](calc/loads_and_cost.xlsx).

### Склад репозиторію

| Тека | Вміст |
|---|---|
| [`models/`](models) | 3D-моделі: повне складання STEP; окремі STEP кожного елемента (люк зліва та справа); труби для лазерного труборізу; складання FreeCAD; болти |
| [`renders/`](renders) | рендери укриття в різних ракурсах |
| [`docs/`](docs) | [складання й монтаж](docs/assembly.md), [розрахунок](docs/calculation.md), [перелік елементів](docs/elements.md), [креслення A3 (PDF) і розкрій (DXF)](docs/drawings), зображення вузлів |
| [`calc/`](calc) | розрахунок навантажень і собівартості (Excel, з формулами) |
| [`src/`](src) | параметрична модель на Python (CadQuery) і скрипти генерації всіх файлів |

**Моделі:**
- [`models/assembly_hatch_left.step`](models/assembly_hatch_left.step) — повне складання одним файлом.
- `models/elements_hatch_left/`, `models/elements_hatch_right/` — один STEP на елемент, у координатах складання:
  - початок — зовнішній кут «підлога / фасад / ліва стіна»; X — ширина, Y — довжина, Z — висота;
  - `assembly_list.csv` — тип, маса, габарит і колір кожного елемента;
  - `bolts_ref.step` — усі болти спрощено, для контролю.
- `models/laser_tubes_*` — кожна унікальна труба у власних координатах (X — вісь труби):
  - `cut_list.csv` — довжини, кути торців, кількість;
  - `holes_table.csv` — координати отворів.
- `models/freecad/` — складання FreeCAD (`.FCStd`) і макрос для їх перескладання.
- `models/bolts/` — зведення болтів за довжинами та перелік кожного болта з координатами.

У SolidWorks: вставити компонент і сумістити початок координат деталі з початком складання.

### Конструкція

- **Панелі.** Стіни, дах і підлога поділені на 26 зварних панелей-рам із труби 60×40×3. Довгі елементи суцільні, короткі впираються в них торцем. Торці та отвори ріже лазерний труборіз, тому панель збирають у кондукторі без розмічання.
- **Фаски вершин.** Чотири трикутні рами (труба на вус 60°) з листом. До рами приварені кутики 50×50×5 зі зрізом торця 35,3°. До діагоналей стін і даху вони кріпляться наскрізними болтами крізь обшивку.
- **Болти.** Усі болтові з'єднання наскрізні: болт М10 проходить крізь обидві стінки кожної труби на своїй осі. Технологічних отворів, заклепкових гайок і шестигранних отворів немає.
  - Якщо пакет впирається в обшивку — головка зовні на листі, гайка всередині.
  - Під гайки та головки — вирізи Ø30 у заповнювачі, пінофолі та профнастилі; сталь не підрізається.
  - Усього 535 болтів: М10×90 — 294, ×100 — 90, ×130 — 107, ×200 — 44.
- **Підлога.** Лист підлоги приварений до рам панелей підлоги, тому знизу нічого не виступає.
- **Двері та люк:**
  - петлі наборні: кожна половина — опорна пластина 5 мм і «млинці» 5 мм (лазер), вісь Ø16; на дверях 3 петлі по 8 млинців, на люку 3 по 6;
  - запори поворотні: вісь Ø20, ручки-важелі з обох боків, захисні пластини 70×70×5 закривають отвір зсередини та ззовні;
  - ручки горизонтальні, Ø20;
  - полотно відчиняється назовні: ударна хвиля притискає його до стійок прорізу.
- **Перевірки моделі.** Деталі не перетинаються між собою. Болти не перетинаються з деталями й одне з одним. Двері та люк повертаються на 0–100° без зачіпань. Перевірено для обох варіантів люка.

| | |
|---|---|
| ![Петля](docs/images/hinge.png) | ![Запор зсередини](docs/images/latch_inside.png) |
| ![Кутик рами фаски](docs/images/chamfer_bracket.png) | ![Інтер'єр](renders/10_inside_front_removed.png) |

### Складання

Коротко:
1. Підлога → прогон підлоги.
2. Стіни (рама з листом).
3. Опорні кутики, прогон даху, колона.
4. Дах.
5. Рами фасок.
6. Двері, люк.
7. Заповнювач, пінофол, профнастил.
8. Лавки.

Монтують дві людини, ≈ 20 люд·год. Докладно — у [docs/assembly.md](docs/assembly.md).

### Повторна генерація

Модель параметрична: усі файли репозиторію отримані скриптами з [`src/`](src) (див. [src/README.md](src/README.md)).

### Підтримати проєкт

Модель, розрахунки й документація відкриті й безкоштовні. Донати підуть на:
- виготовлення укриття для натурних випробувань (завал, вибухова хвиля);
- розрахунок МСЕ;
- доопрацювання документації.

Способи підтримки:
- Банка monobank: [send.monobank.ua/jar/7KGmbBwakz](https://send.monobank.ua/jar/7KGmbBwakz)
- Patreon: [patreon.com/VLR888](https://www.patreon.com/VLR888)
- PayPal: [win_admin@ukr.net](https://www.paypal.com/donate/?business=win_admin%40ukr.net&currency_code=USD)

### Співпраця

Шукаємо:
- виробничих партнерів (лазерне різання, зварювання, фарбування);
- випробувальні лабораторії;
- інженерів-розрахунківців;
- волонтерські організації, громади та компанії, яким потрібні укриття.

Пишіть на **win_admin@ukr.net** або створіть [Issue](../../issues). Як долучитися до розробки — у [CONTRIBUTING.md](CONTRIBUTING.md).

### Комерційне використання

Виготовлення на продаж, продаж або платний монтаж укриття за цією документацією можливі лише з дозволу автора. Для комерційної ліцензії пишіть на **win_admin@ukr.net**.

### Ліцензія

[CC BY-NC-SA 4.0](LICENSE). Можна вивчати, використовувати та допрацьовувати із зазначенням автора та під тією ж ліцензією. Комерційне використання — лише з дозволу автора.

---

## English

The Mobile Shelter is a collapsible steel protective structure for homes, offices and other buildings. It creates a safe zone for people in case of structural collapse and blast waves.

Every part fits through a standard door, so the shelter is carried in piece by piece and bolted together inside the room, with no on-site welding. The heaviest single part is the door leaf, 85 kg.

- **Construction.** The frame is made of laser-cut 60×40×3 mm steel tube. The outside is 5 mm steel plate; the inside has 50 mm infill, foil insulation and corrugated lining. The roof is reinforced by a central column and girders.
- **Size and capacity.** Overall size is 2000×2300×2150 mm and the weight is about 2 t. It is designed for 6 seated people (0.6 m² per person, Ukrainian code DBN V.2.2-5:2023).
- **Loads.** In theory the roof carries a uniform load of up to 57 kPa (≈ 5.8 t/m²). That is equivalent to a sudden 1.8 m rubble collapse or a 500 kg/m² slab falling from 0.5 m.

These figures are engineering estimates that still need FEA and full-scale testing.

### Key specifications

| Parameter | Value |
|---|---|
| Outer dimensions | 2000 × 2300 × 2150 mm |
| Shape | box with triple chamfers at the 4 top corners (400 mm leg); octagonal roof |
| Interior | ≈ 1.8 × 2.1 m, height ≈ 2.0 m; 2 benches along the side walls |
| Capacity | 6 seated people (0.6 m² per person, DBN V.2.2-5:2023) |
| Frame | 60×40×3 steel tube (60 mm across the wall), 233 tubes, 104 types |
| Skin | 5 mm steel plate outside; inside 50 mm infill, 5 mm foil insulation, 0.45 mm corrugated sheet (ribs vertical) |
| Roof reinforcement | central column 80×80×4, girders 100×60×4 (floor and roof) |
| Door | 720 × 1900 opening, leaf opens outward, 3 hinges, 2 latches operable from both sides |
| Emergency hatch | 500 × 600 (sill at 452 mm), fits in the left or right wall |
| Joints | welded panels (laser-cut tubes, butt welds); M10 8.8 bolts between parts, through holes Ø11 only |
| Weldments / parts in assembly | 33 / 137 |
| Weight | ≈ 2.02 t (with benches) |
| Cost estimate (manual labour, outsourced laser cutting) | ≈ 278,000 UAH (≈ $6,200), excluding VAT and delivery |

### Calculated protection (estimate)

| Load case | Result |
|---|---|
| Ultimate uniform roof load | **57 kPa** (governed by roof beams) |
| Sudden rubble collapse (γ = 16 kN/m³, Kd = 2) | ≈ **1.8 m** |
| 500 kg/m² slab falling from 0.5 m | residual deflection ≈ 47 mm (limit 150 mm) |
| Roof girder / roof plate / column | 68 / 144 / 153 kPa |
| Wall under blast (impulse 100 kPa·ms, assumed) | deflection ≈ 7 mm |

Method and all intermediate values are in [docs/calculation.md](docs/calculation.md) and in the spreadsheet [calc/loads_and_cost.xlsx](calc/loads_and_cost.xlsx).

### Repository contents

| Folder | Contents |
|---|---|
| [`models/`](models) | 3D models: full STEP assembly; one STEP per element (hatch left and right); tubes for the laser tube cutter; FreeCAD assemblies; bolts |
| [`renders/`](renders) | renders of the shelter from different angles |
| [`docs/`](docs) | [assembly guide](docs/assembly.md), [calculation](docs/calculation.md), [element list](docs/elements.md), [A3 drawings (PDF) and cutting layout (DXF)](docs/drawings), detail images |
| [`calc/`](calc) | load and cost calculation (Excel, with formulas) |
| [`src/`](src) | parametric Python model (CadQuery) and the scripts that generate every file |

**Models:**
- [`models/assembly_hatch_left.step`](models/assembly_hatch_left.step) — full assembly in one file.
- `models/elements_hatch_left/`, `models/elements_hatch_right/` — one STEP per element, in assembly coordinates:
  - origin at the outer corner "floor / front / left wall"; X — width, Y — length, Z — height;
  - `assembly_list.csv` — type, mass, size and colour of each element;
  - `bolts_ref.step` — all bolts, simplified, for checking.
- `models/laser_tubes_*` — every unique tube in its own coordinates (X along the tube axis):
  - `cut_list.csv` — lengths, end angles, quantities;
  - `holes_table.csv` — hole coordinates.
- `models/freecad/` — FreeCAD assemblies (`.FCStd`) and the macro that rebuilds them.
- `models/bolts/` — bolt summary by length and a list of every bolt with coordinates.

In SolidWorks, insert a component and align the part origin with the assembly origin.

Text inside the models, spreadsheets and drawings is in Ukrainian.

### Design

- **Panels.** Walls, roof and floor are split into 26 welded panel frames of 60×40×3 tube. Long members are continuous; short members butt against them. Tube ends and holes are laser-cut, so a panel is assembled in a jig without marking out.
- **Corner chamfers.** Four triangular frames (tubes mitred at 60°) with a plate. Angles 50×50×5 with a 35.3° end cut are welded to each frame and bolted through the skin to the wall and roof diagonals.
- **Bolts.** All bolted joints are through-bolted: an M10 bolt passes through both walls of every tube on its axis. There are no access holes, rivet nuts or hex holes.
  - Where the stack reaches the skin, the head sits outside on the plate and the nut inside.
  - Ø30 cut-outs in the infill, insulation and lining clear the nuts and heads; no steel is notched.
  - 535 bolts in total: M10×90 — 294, ×100 — 90, ×130 — 107, ×200 — 44.
- **Floor.** The floor plate is welded to the floor panel frames, so nothing protrudes underneath.
- **Door and hatch:**
  - stacked-plate hinges: each half is a 5 mm base plate plus laser-cut 5 mm "pancakes", Ø16 pin; the door has 3 hinges of 8 pancakes, the hatch 3 of 6;
  - rotary latches: Ø20 spindle, lever handles on both sides, 70×70×5 cover plates sealing the hole inside and outside;
  - horizontal Ø20 handles;
  - the leaf opens outward, so a blast wave presses it against the door frame.
- **Model checks.** No part-to-part clashes. No bolt-to-part or bolt-to-bolt clashes. Door and hatch swing 0–100° freely. Checked for both hatch positions.

### Assembly

In short:
1. Floor → floor girder.
2. Walls (frame with plate).
3. Support angles, roof girder, column.
4. Roof.
5. Chamfer frames.
6. Door, hatch.
7. Infill, insulation, lining.
8. Benches.

Two people, ≈ 20 man-hours. Details: [docs/assembly.md](docs/assembly.md).

### Regenerating files

The model is parametric: every file in this repository is produced by the scripts in [`src/`](src) (see [src/README.md](src/README.md)).

### Support the project

The model, calculations and documentation are open and free. Donations fund:
- building a shelter for full-scale testing (collapse, blast);
- FEA;
- documentation work.

Ways to support:
- monobank jar (Ukrainian bank, any card): [send.monobank.ua/jar/7KGmbBwakz](https://send.monobank.ua/jar/7KGmbBwakz)
- Patreon: [patreon.com/VLR888](https://www.patreon.com/VLR888)
- PayPal: [win_admin@ukr.net](https://www.paypal.com/donate/?business=win_admin%40ukr.net&currency_code=USD)

### Collaboration

We are looking for:
- manufacturing partners (laser cutting, welding, coating);
- test laboratories;
- structural engineers;
- NGOs, municipalities and companies that need shelters.

Contact **win_admin@ukr.net** or open an [Issue](../../issues). How to contribute: [CONTRIBUTING.md](CONTRIBUTING.md).

### Commercial use

Manufacturing for sale, selling or paid installation based on this documentation requires the author's permission. For a commercial license, contact **win_admin@ukr.net**.

### License

[CC BY-NC-SA 4.0](LICENSE). You may study, use and adapt it with attribution and under the same license. Commercial use requires the author's permission.
