# V5 — конструкция по узлам / design by assembly unit

| Папка | Узел | Unit |
|---|---|---|
| [Диск](Диск) | метательный диск, коготь, крестовина | throwing disc, claw, steel hub |
| [Трек](Трек) | пол, стенка, канал выхода; расчёт броска | track floor, wall, exit channel; throw simulation |
| [Кривошип](Кривошип) | кривошип, пружина, обгонная муфта, кулачки | crank, spring, one-way clutch, cams |
| [Привод](Привод) | мотор, цепь, валы, рама | motor, chain, shafts, frame |
| [Анимация_V5](Анимация_V5) | скрипты роликов Blender | Blender animation scripts |

В каждой папке узла: `STEP/` — каждая деталь и сборка узла, `STL/` — только печатные детали, `DXF/` — плоские стальные детали, чертёж PDF, генератор `gen_*.py` (CadQuery), стыковочные размеры `*_params.json`, расчёты `*.txt`.

Each unit folder holds: `STEP/` (every part and the unit assembly), `STL/` (3D-printed parts only), `DXF/` (flat steel parts), PDF drawing, `gen_*.py` generator (CadQuery), interface dimensions `*_params.json`, calculations `*.txt`.

**Не вошло в репозиторий / not included:** сцены Blender (`blender/*.blend`, `blender/meshes/`) и кадры рендеров. В описаниях узлов ссылки на них оставлены для истории. Готовые картинки — в [docs/images](../../docs/images), ролики — в [video](../../video). Скрипты из `Анимация_V5` строят сцены из сеток, которые сначала нужно получить из STEP.

Blender scenes and render frames are not included; the unit READMEs still mention them. Final pictures are in `docs/images`, videos in `video`. The scripts in `Анимация_V5` need meshes exported from the STEP files first.

[01_Решения.md](01_Решения.md) — принятые решения по материалам, печати и приводу V5.
