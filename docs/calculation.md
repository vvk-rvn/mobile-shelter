# Розрахунок: навантаження й собівартість / Calculation: loads and cost

**[Українська](#українська) · [English](#english)**

---

## Українська

Усі формули — у таблиці [calc/loads_and_cost.xlsx](../calc/loads_and_cost.xlsx). Аркуші: «Вихідні», «Навантаження», «Вартість», «Порівняння». Сині комірки — введення, зелені — кількості з 3D-моделі. Якщо змінити ціни чи параметри, підсумок перерахується.

> **Статус:** оціночний розрахунок для вибору конструктивних рішень. Перед виробництвом потрібні розрахунок методом скінченних елементів і натурні випробування.

### Вихідні дані

| Параметр | Значення |
|---|---|
| Габарити зовнішні W × D × H | 2000 × 2300 × 2150 мм |
| Фаски вершин, катет | 400 мм |
| Труба каркаса 60×40×3 | A = 564 мм², Wpl = 11 211 мм³, I = 281 592 мм⁴ |
| Прогони 100×60×4 | Wpl = 39 952 мм³ |
| Колона 80×80×4, довжина 1900 мм | A = 1216 мм², I = 1,13·10⁶ мм⁴ |
| Сталь | Ст3 / S245: fy = 245 МПа, E = 210 ГПа |
| Проліт балок даху | 1150 мм (від стіни до прогону), крок 292 мм |
| Проліт прогону даху | 1000 мм (від опорного кутика до колони) |

### Методика

- **Дах при завалі.** Розрахунок за граничною рівновагою (пластичний шарнір), коефіцієнт надійності γ = 1 (аварійна ситуація). Перевіряються:
  - балки даху — рівномірне навантаження з вантажною смугою, що дорівнює кроку балок;
  - лист даху між балками — без урахування мембранного ефекту, із запасом;
  - прогон даху — вантажна смуга D/2;
  - колона та стійки стін — стійкість за EN 1993-1-1, крива c;
  - перемичка дверей.

  Межа даху — найменша з цих меж.
- **Ослаблення отворами.** Ø11 у розтягнутій полиці балки зменшує Wpl на 8,4 % (EN 1993-1-1, 6.2.5). Отвори в стиснутій полиці зайняті болтами й не враховуються. Болти листа стоять на 0,35 прольоту, де момент становить 0,91 від максимального, тож межу визначає середина прольоту.
- **Раптовий завал.** Висота завалу з питомою вагою 16 кН/м³ і коефіцієнтом динамічності 2, яку витримує дах.
- **Падіння плити.** Енергетичний метод: плита 500 кг/м² падає з 0,5 м. Робота пластичного деформування даху порівнюється з енергією удару; допустимий залишковий прогин — 150 мм.
- **Ударна хвиля.** Стіна — система з одним ступенем вільності (SDOF), імпульсний режим, коефіцієнт зведення маси 0,66. Імпульс 100 кПа·мс прийнято умовно; його уточнюють випробуванням.

### Результати

| Перевірка | Значення |
|---|---:|
| Пластичний момент труби 60×40×3 | 2,75 кН·м |
| Межа за балками даху | **57,0 кПа** |
| Межа за листом даху | 144 кПа |
| Межа за прогоном даху | 68 кПа |
| Колона: λ̄ = 0,68, несуча здатність 220 кН | 153 кПа |
| Стійки стін: несуча здатність 71 кН | 569 кПа |
| Дві стійки під опорним кутиком прогону | 330 кПа |
| Перемичка дверей | 197 кПа |
| **Граничне навантаження на дах** | **57 кПа** (балки даху) |
| Раптовий завал | 1,78 м |
| Залишковий прогин від падіння плити | 47 мм — OK |
| Стіна: опір / маса / період | 16,5 кПа / 64,5 кг/м² / 47,7 мс |
| Стіна: максимальний прогин / кут повороту на опорі | 7,1 мм / 0,38° |

### Порівняння варіантів (однакові габарити)

| Показник | Без колони та фасок | Фаски по ребрах даху + колона | **Фаски вершин + колона (прийнято)** |
|---|---:|---:|---:|
| Граничне навантаження на дах, кПа | 11 | 49 | **57** |
| Раптовий завал, м | 0,34 | 1,53 | **1,78** |

### Кількості з 3D-моделі

| Позиція | Кількість |
|---|---:|
| Труба 60×40×3 | 153,7 м, 233 деталі (104 типи) |
| Зварних вузлів | 374 |
| Лист 5 мм | 26,2 м², 1029 кг, 31 лист розкрою |
| Отворів у трубах (лазер) | 1582 |
| Болтів М10 | 535 (417 — крізь лист обшивки, 118 — внутрішні стики) |
| Колона, прогони, кутики | 65,6 кг |
| Петлі, осі, запори, ручки | 16,1 кг |
| Лавки (каркас) | 50,7 кг + 8 дощок |
| Заповнювач / пінофол / профнастил | 18,2 / 16,3 / 13,6 м² |
| **Маса конструкції** | **≈ 2019 кг** |

### Собівартість

Ручна праця, лазер і фарбування на аутсорсі. Ціни станом на жовтень 2026 року, грн без ПДВ.

| Стаття | грн |
|---|---:|
| Труба 60×40×3 | 39 309 |
| Колона, прогони, пластини | 3 788 |
| Лист 5 мм | 59 145 |
| Заповнювач / пінофол / профнастил | 5 107 / 979 / 4 885 |
| Болти М10 | 12 145 |
| Зварювальні витратні матеріали | 5 610 |
| Вентлабіринт, кріплення облицювання, ущільнювач | 14 000 |
| Петлі, запори, ручки, осі | 2 254 |
| Лавки | 4 208 |
| Лазер: лист / труба | 6 831 / 15 231 |
| Фарбування листа / ґрунт каркаса | 11 532 / 3 841 |
| Оплата праці (цех ≈ 150 люд·год + монтаж 20 люд·год) | 42 475 |
| **Прямі витрати** | **231 340** |
| Накладні витрати (20 %) | 46 268 |
| **Собівартість** | **≈ 277 600 грн (≈ $6 170 при 45 грн/$)** |

Ціна 1 кПа несучої здатності даху — близько 4 870 грн/кПа.

---

## English

All formulas are in the spreadsheet [calc/loads_and_cost.xlsx](../calc/loads_and_cost.xlsx); its labels are in Ukrainian. Sheets: «Вихідні» (inputs), «Навантаження» (loads), «Вартість» (cost), «Порівняння» (comparison). Blue cells are inputs, green cells are quantities from the 3D model. Change prices or parameters and the totals recalculate.

> **Status:** an engineering estimate for choosing design options. FEA and full-scale testing are required before production.

### Inputs

| Parameter | Value |
|---|---|
| Outer dimensions W × D × H | 2000 × 2300 × 2150 mm |
| Corner chamfer leg | 400 mm |
| Frame tube 60×40×3 | A = 564 mm², Wpl = 11 211 mm³, I = 281 592 mm⁴ |
| Girders 100×60×4 | Wpl = 39 952 mm³ |
| Column 80×80×4, length 1900 mm | A = 1216 mm², I = 1.13·10⁶ mm⁴ |
| Steel | S245: fy = 245 MPa, E = 210 GPa |
| Roof beam span | 1150 mm (wall to girder), spacing 292 mm |
| Roof girder span | 1000 mm (support angle to column) |

### Method

- **Roof under rubble.** Limit-state (plastic hinge) analysis with partial factor γ = 1 (accidental situation). Checked members:
  - roof beams under uniform load, with a load strip equal to the beam spacing;
  - roof plate between beams, membrane action ignored (conservative);
  - roof girder, load strip D/2;
  - column and wall posts, buckling per EN 1993-1-1, curve c;
  - door lintel.

  The roof limit is the smallest of these.
- **Hole reduction.** A Ø11 hole in the tension flange reduces Wpl by 8.4 % (EN 1993-1-1, 6.2.5). Holes in the compression flange are filled by bolts and ignored. Skin bolts sit at 0.35 of the span, where the moment is 0.91 of the maximum, so midspan governs.
- **Sudden rubble collapse.** The rubble height (unit weight 16 kN/m³, dynamic factor 2) the roof can carry.
- **Falling slab.** Energy method: a 500 kg/m² slab falls from 0.5 m. Plastic work of the roof is compared with impact energy; permissible residual deflection is 150 mm.
- **Blast.** The wall is treated as a single-degree-of-freedom (SDOF) system in the impulsive regime, mass factor 0.66. The 100 kPa·ms impulse is an assumption to be refined by testing.

### Results

| Check | Value |
|---|---:|
| Plastic moment of 60×40×3 tube | 2.75 kN·m |
| Limit by roof beams | **57.0 kPa** |
| Limit by roof plate | 144 kPa |
| Limit by roof girder | 68 kPa |
| Column: λ̄ = 0.68, capacity 220 kN | 153 kPa |
| Wall posts: capacity 71 kN | 569 kPa |
| Two posts under the girder support angle | 330 kPa |
| Door lintel | 197 kPa |
| **Ultimate roof load** | **57 kPa** (roof beams) |
| Sudden rubble collapse | 1.78 m |
| Residual deflection from falling slab | 47 mm — OK |
| Wall: resistance / mass / period | 16.5 kPa / 64.5 kg/m² / 47.7 ms |
| Wall: maximum deflection / support rotation | 7.1 mm / 0.38° |

### Design options compared (same overall size)

| Indicator | No column, no chamfers | Roof-edge chamfers + column | **Corner chamfers + column (adopted)** |
|---|---:|---:|---:|
| Ultimate roof load, kPa | 11 | 49 | **57** |
| Sudden rubble collapse, m | 0.34 | 1.53 | **1.78** |

### Quantities from the 3D model

| Item | Quantity |
|---|---:|
| Tube 60×40×3 | 153.7 m, 233 parts (104 types) |
| Weld joints | 374 |
| 5 mm plate | 26.2 m², 1029 kg, 31 cutting sheets |
| Holes in tubes (laser) | 1582 |
| M10 bolts | 535 (417 through skin plates, 118 internal joints) |
| Column, girders, angles | 65.6 kg |
| Hinges, pins, latches, handles | 16.1 kg |
| Benches (frames) | 50.7 kg + 8 boards |
| Infill / insulation / lining | 18.2 / 16.3 / 13.6 m² |
| **Total mass** | **≈ 2019 kg** |

### Cost

Manual labour; laser cutting and coating outsourced. Prices as of October 2026, UAH excluding VAT.

| Item | UAH |
|---|---:|
| Tube 60×40×3 | 39 309 |
| Column, girders, plates | 3 788 |
| 5 mm plate | 59 145 |
| Infill / insulation / lining | 5 107 / 979 / 4 885 |
| M10 bolts | 12 145 |
| Welding consumables | 5 610 |
| Ventilation labyrinth, lining fixings, seals | 14 000 |
| Hinges, latches, handles, pins | 2 254 |
| Benches | 4 208 |
| Laser: plate / tube | 6 831 / 15 231 |
| Plate coating / frame primer | 11 532 / 3 841 |
| Labour (workshop ≈ 150 man-h + installation 20 man-h) | 42 475 |
| **Direct costs** | **231 340** |
| Overheads (20 %) | 46 268 |
| **Cost** | **≈ 277 600 UAH (≈ $6 170 at 45 UAH/$)** |

Cost per 1 kPa of roof capacity: about 4 870 UAH/kPa.
