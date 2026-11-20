# Mario & Luigi — спрайт-лист SMB1 (NES). Точная BOX-CUT раскладка

Лист: `NES_-_Super_Mario_Bros._-_Playable_Characters_-_Mario_&_Luigi.png`, 584×469, фон RGB(0,41,140).

## Метод
- Нарезка через **явный словарь прямоугольников** `RECTS` в `slice_mario.py` (BOX-CUT).
- Координаты каждого кадра заданы как **(left, top, right, bottom)** включительно.
- Никакой грубой горизонтальной сетки — каждое состояние вырезано по своей реальной рамке.
- Имя кадра: `<char>_<form>_<state>_<idx>.png` (`mario`/`luigi`, форма `small`/`big`).

Самопроверка встроена в скрипт: каждый кадр должен содержать ровно одну доминирующую фигуру.

## Как запустить
```bash
python slice_mario.py -i <лист.png> -o out            # вырезать кадры
python slice_mario.py -i <лист.png> -o out --show-grid  # + контактный лист с рамками
```

## Состояния и макеты полос


## Полная таблица кадров (координаты left, top, right, bottom)

| Кадр | L | T | R | B | Персонаж |
|------|---|---|---|---|----------|
| `luigi_big_climb_055` | 516 | 31 | 531 | 62 | luigi |
| `luigi_big_crouch_052` | 462 | 31 | 477 | 62 | luigi |
| `luigi_big_crouch_081` | 442 | 72 | 457 | 103 | luigi |
| `luigi_big_death_056` | 534 | 31 | 549 | 62 | luigi |
| `luigi_big_idle_073` | 288 | 88 | 303 | 103 | luigi |
| `luigi_big_jump_down_050` | 424 | 31 | 439 | 62 | luigi |
| `luigi_big_jump_down_079` | 398 | 88 | 413 | 103 | luigi |
| `luigi_big_jump_up_049` | 404 | 40 | 419 | 63 | luigi |
| `luigi_big_jump_up_078` | 380 | 88 | 395 | 103 | luigi |
| `luigi_big_run_000_045` | 326 | 32 | 341 | 63 | luigi |
| `luigi_big_run_000_076` | 344 | 72 | 359 | 103 | luigi |
| `luigi_big_run_001_046` | 344 | 32 | 359 | 63 | luigi |
| `luigi_big_run_001_077` | 362 | 72 | 377 | 103 | luigi |
| `luigi_big_run_002_047` | 364 | 32 | 379 | 63 | luigi |
| `luigi_big_run_003_048` | 384 | 32 | 399 | 63 | luigi |
| `luigi_big_skid_051` | 442 | 31 | 457 | 62 | luigi |
| `luigi_big_skid_080` | 424 | 72 | 439 | 103 | luigi |
| `luigi_big_stand_043` | 288 | 32 | 303 | 63 | luigi |
| `luigi_big_stand_alt_044` | 308 | 32 | 323 | 63 | luigi |
| `luigi_big_swim_000_053` | 480 | 31 | 495 | 62 | luigi |
| `luigi_big_swim_001_054` | 498 | 31 | 513 | 62 | luigi |
| `luigi_big_victory_057` | 552 | 31 | 567 | 62 | luigi |
| `luigi_big_walk_000_074` | 306 | 80 | 321 | 103 | luigi |
| `luigi_big_walk_001_075` | 324 | 72 | 339 | 103 | luigi |
| `luigi_small_crouch_023` | 462 | 8 | 477 | 23 | luigi |
| `luigi_small_death_026` | 516 | 8 | 531 | 23 | luigi |
| `luigi_small_idle_014` | 288 | 8 | 303 | 23 | luigi |
| `luigi_small_jump_down_021` | 424 | 8 | 439 | 23 | luigi |
| `luigi_small_jump_up_020` | 404 | 8 | 419 | 23 | luigi |
| `luigi_small_run_000_017` | 344 | 8 | 359 | 23 | luigi |
| `luigi_small_run_001_018` | 364 | 8 | 379 | 23 | luigi |
| `luigi_small_run_002_019` | 384 | 8 | 399 | 23 | luigi |
| `luigi_small_skid_022` | 442 | 8 | 457 | 23 | luigi |
| `luigi_small_swim_000_024` | 480 | 8 | 495 | 23 | luigi |
| `luigi_small_swim_001_025` | 498 | 8 | 513 | 23 | luigi |
| `luigi_small_victory_027` | 534 | 8 | 549 | 23 | luigi |
| `luigi_small_walk_000_015` | 308 | 8 | 323 | 23 | luigi |
| `luigi_small_walk_001_016` | 326 | 8 | 341 | 23 | luigi |
| `mario_big_climb_040` | 228 | 31 | 243 | 62 | mario |
| `mario_big_climb_108` | 228 | 139 | 243 | 170 | mario |
| `mario_big_crouch_037` | 174 | 31 | 189 | 62 | mario |
| `mario_big_crouch_066` | 154 | 72 | 169 | 103 | mario |
| `mario_big_crouch_105` | 174 | 139 | 189 | 170 | mario |
| `mario_big_crouch_119` | 154 | 180 | 169 | 211 | mario |
| `mario_big_death_041` | 246 | 31 | 261 | 62 | mario |
| `mario_big_death_069` | 208 | 77 | 223 | 103 | mario |
| `mario_big_death_109` | 246 | 139 | 261 | 170 | mario |
| `mario_big_death_122` | 208 | 185 | 223 | 211 | mario |
| `mario_big_frame_070` | 460 | 77 | 475 | 103 | mario |
| `mario_big_frame_071` | 478 | 77 | 493 | 103 | mario |
| `mario_big_frame_072` | 496 | 77 | 511 | 103 | mario |
| `mario_big_frame_123` | 380 | 180 | 395 | 209 | mario |
| `mario_big_frame_124` | 398 | 180 | 413 | 209 | mario |
| `mario_big_frame_125` | 416 | 180 | 431 | 209 | mario |
| `mario_big_frame_126` | 434 | 180 | 449 | 209 | mario |
| `mario_big_frame_127` | 452 | 180 | 467 | 209 | mario |
| `mario_big_idle_058` | 0 | 88 | 15 | 103 | mario |
| `mario_big_idle_111` | 0 | 196 | 15 | 211 | mario |
| `mario_big_jump_down_035` | 136 | 31 | 151 | 62 | mario |
| `mario_big_jump_down_064` | 110 | 88 | 125 | 103 | mario |
| `mario_big_jump_down_103` | 136 | 139 | 151 | 175 | mario |
| `mario_big_jump_down_117` | 110 | 196 | 125 | 211 | mario |
| `mario_big_jump_up_034` | 116 | 40 | 131 | 63 | mario |
| `mario_big_jump_up_063` | 92 | 88 | 107 | 103 | mario |
| `mario_big_jump_up_102` | 116 | 148 | 131 | 171 | mario |
| `mario_big_jump_up_116` | 92 | 196 | 107 | 211 | mario |
| `mario_big_run_000_030` | 38 | 32 | 53 | 63 | mario |
| `mario_big_run_000_061` | 56 | 72 | 71 | 103 | mario |
| `mario_big_run_000_098` | 38 | 140 | 53 | 175 | mario |
| `mario_big_run_000_114` | 56 | 180 | 71 | 211 | mario |
| `mario_big_run_001_031` | 56 | 32 | 71 | 63 | mario |
| `mario_big_run_001_062` | 74 | 72 | 89 | 103 | mario |
| `mario_big_run_001_099` | 56 | 140 | 71 | 175 | mario |
| `mario_big_run_001_115` | 74 | 180 | 89 | 211 | mario |
| `mario_big_run_002_032` | 76 | 32 | 91 | 63 | mario |
| `mario_big_run_002_100` | 76 | 140 | 91 | 175 | mario |
| `mario_big_run_003_033` | 96 | 32 | 111 | 63 | mario |
| `mario_big_run_003_101` | 96 | 140 | 111 | 171 | mario |
| `mario_big_skid_036` | 154 | 31 | 169 | 62 | mario |
| `mario_big_skid_065` | 136 | 72 | 151 | 103 | mario |
| `mario_big_skid_104` | 154 | 139 | 169 | 175 | mario |
| `mario_big_skid_118` | 136 | 180 | 151 | 211 | mario |
| `mario_big_stand_028` | 0 | 32 | 15 | 63 | mario |
| `mario_big_stand_096` | 0 | 140 | 15 | 175 | mario |
| `mario_big_stand_alt_029` | 20 | 32 | 35 | 63 | mario |
| `mario_big_stand_alt_097` | 20 | 140 | 35 | 175 | mario |
| `mario_big_swim_000_038` | 192 | 31 | 207 | 62 | mario |
| `mario_big_swim_000_067` | 172 | 77 | 187 | 103 | mario |
| `mario_big_swim_000_106` | 192 | 139 | 207 | 170 | mario |
| `mario_big_swim_000_120` | 172 | 185 | 187 | 211 | mario |
| `mario_big_swim_001_039` | 210 | 31 | 225 | 62 | mario |
| `mario_big_swim_001_068` | 190 | 77 | 205 | 103 | mario |
| `mario_big_swim_001_107` | 210 | 139 | 225 | 170 | mario |
| `mario_big_swim_001_121` | 190 | 185 | 205 | 211 | mario |
| `mario_big_victory_042` | 264 | 31 | 279 | 62 | mario |
| `mario_big_victory_110` | 264 | 139 | 279 | 170 | mario |
| `mario_big_walk_000_059` | 18 | 80 | 33 | 103 | mario |
| `mario_big_walk_000_112` | 18 | 188 | 33 | 211 | mario |
| `mario_big_walk_001_060` | 36 | 72 | 51 | 103 | mario |
| `mario_big_walk_001_113` | 36 | 180 | 51 | 211 | mario |
| `mario_small_crouch_009` | 174 | 8 | 189 | 23 | mario |
| `mario_small_crouch_091` | 174 | 116 | 189 | 131 | mario |
| `mario_small_death_012` | 228 | 8 | 243 | 23 | mario |
| `mario_small_death_094` | 228 | 116 | 243 | 131 | mario |
| `mario_small_idle_000` | 0 | 8 | 15 | 23 | mario |
| `mario_small_idle_082` | 0 | 116 | 15 | 131 | mario |
| `mario_small_jump_down_007` | 136 | 8 | 151 | 23 | mario |
| `mario_small_jump_down_089` | 136 | 116 | 151 | 131 | mario |
| `mario_small_jump_up_006` | 116 | 8 | 131 | 23 | mario |
| `mario_small_jump_up_088` | 116 | 116 | 131 | 131 | mario |
| `mario_small_run_000_003` | 56 | 8 | 71 | 23 | mario |
| `mario_small_run_000_085` | 56 | 116 | 71 | 131 | mario |
| `mario_small_run_001_004` | 76 | 8 | 91 | 23 | mario |
| `mario_small_run_001_086` | 76 | 116 | 91 | 131 | mario |
| `mario_small_run_002_005` | 96 | 8 | 111 | 23 | mario |
| `mario_small_run_002_087` | 96 | 116 | 111 | 131 | mario |
| `mario_small_skid_008` | 154 | 8 | 169 | 23 | mario |
| `mario_small_skid_090` | 154 | 116 | 169 | 131 | mario |
| `mario_small_swim_000_010` | 192 | 8 | 207 | 23 | mario |
| `mario_small_swim_000_092` | 192 | 116 | 207 | 131 | mario |
| `mario_small_swim_001_011` | 210 | 8 | 225 | 23 | mario |
| `mario_small_swim_001_093` | 210 | 116 | 225 | 131 | mario |
| `mario_small_victory_013` | 246 | 8 | 261 | 23 | mario |
| `mario_small_victory_095` | 246 | 116 | 261 | 131 | mario |
| `mario_small_walk_000_001` | 20 | 8 | 35 | 23 | mario |
| `mario_small_walk_000_083` | 20 | 116 | 35 | 131 | mario |
| `mario_small_walk_001_002` | 38 | 8 | 53 | 23 | mario |
| `mario_small_walk_001_084` | 38 | 116 | 53 | 131 | mario |

## Итоги нарезки
- Всего кадров: 128
- Марио: 90, Луиджи: 38
- Самопроверка: все кадры прошли (по одной доминирующей фигуре).

## Примечание
Лист нерегулярный: персонаж и поза определены по цвету костюма (Марио — красный, Луиджи — зелёный) и по высоте/форме кадра. Имена состояний следуют стандартной анимационной схеме SMB1; проверьте позу каждого кадра по контактному листу и при желании переименуйте поля `RECTS` — это безопасно и ожидаемо.