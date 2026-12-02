# SESSION_START — Начало сессии (восстановление после сбоя)

## 1. Роль агента
Агент ведёт рефакторинг и развитие JumpGame (Python + pygame, MVC, SOLID).
Правки-на-копирование; архивы НЕ грузятся (лимит ~262k токенов).

## 2. Состояние проекта
- База после рефакторинга (Фазы 1-13): 320 passed, оценка ~9,5/10.
- Графика 90-х: ФР-1..ФР-4 ЗАКРЫТЫ, база 353 passed.
  * SpriteSource (контракт источников кадров, PNG + procedural).
  * ProceduralPixelArt (ASCII-генератор героя/врагов/монет/тайлов).
  * Автотайлинг платформ (маски соседей).
  * ParallaxBackground (контракт + многослойный темиезированный фон).
- mypy 0 ошибок, ruff чистый, покрытие >80%.

## 3. Как применять правки
1. Агент выдаёт код/фрагменты.
2. Пользователь применяет вручную.
3. pytest tests/ -q (база 353).
4. При падении — трейсбэк.
5. Коммит.

## 4. Ключевые файлы графики
- views/sprites/sprite_source.py, procedural.py
- views/tiles/autotile.py, views/tiles/retro.py
- views/backgrounds/background.py, retro.py
- views/character_view.py 