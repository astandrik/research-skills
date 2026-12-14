# Изменения для math-research

[Патч](research-workflow.patch) меняет четыре Markdown-файла скилла [math-research](https://github.com/jmf-enigma/math-research) на базе [коммита 00ea96c](https://github.com/jmf-enigma/math-research/tree/00ea96c98f32f83c0d7b3227ffd5e16c365fd81e). Все скрипты, примеры и остальные файлы сохраняются из исходной версии. Автор исходного скилла — Mingfei Jiang, © 2026. См. [лицензию MIT](LICENSE).

Патч объединяет изменения из [PR №2](https://github.com/jmf-enigma/math-research/pull/2) на [6dbad4d](https://github.com/astandrik/math-research/commit/6dbad4dc5dab8be4b19a4f6d0948006596d14d61) и [PR №3](https://github.com/jmf-enigma/math-research/pull/3) на [d2adc8b](https://github.com/astandrik/math-research/commit/d2adc8b11a7b2f46c15f93a0ee48cf42d048a86b). Применяйте его один раз к указанной исходной ревизии. Если у вас уже есть [ранняя версия патча](https://github.com/astandrik/research-skills/tree/5b1533fa0ab77d980c2ea18ba44d5d47aa5e37c8/patches/math-research), подготовьте новую копию рядом и сравните их.

## Что изменится

| Задача | Какую проверку добавляет патч | Где |
| --- | --- | --- |
| Найти недостающую лемму Lean | Сначала искать по типу в проекте и закреплённых зависимостях. Проверить видимость объявления, гипотезы, порядок кванторов и вывод. Для публичного кода сверить коммит и строки. Проверить применение на исходной цели и аксиомы. | `SKILL.md`, `references/external-proof-pattern-scan.md` |
| Исключить семейство случаев | Обосновать, что каждое решение проходит фильтр. Проверить, есть ли свидетель, удовлетворяющий оставленным условиям, в том числе на границе. Для вывода о существовании решения показать, как перенести свидетеля в исходную задачу. | `references/tool-assisted-proof-patterns.md` |
| Проверить первый выход и эквивалентность состояний | Для точного первого выхода на шаге K проверить условие остановки и исключить более ранние выходы. Убедиться, что состояния с одинаковым представлением дают одинаковый ответ на исходный вопрос. | `references/representation-witness.md` |

## Применение

Запустите из корня `research-skills`. Команды создают отдельный каталог `../math-research` рядом с репозиторием. Если он занят, выберите другое имя. Патч попадёт в индекс Git, чтобы можно было сверить хеш всего дерева до установки. Команды не создают коммит и не меняют установленные скиллы.

```sh
(
  set -eu
  patch_file="$PWD/patches/math-research/research-workflow.patch"
  base=00ea96c98f32f83c0d7b3227ffd5e16c365fd81e
  target=../math-research
  test -f "$patch_file"
  test ! -e "$target" && test ! -L "$target" || exit 1
  git clone --no-checkout https://github.com/jmf-enigma/math-research.git "$target"
  cd "$target"
  git checkout --detach "$base"
  test "$(git rev-parse HEAD)" = "$base"
  test -z "$(git status --porcelain)"
  git update-index --refresh
  git apply --index --check "$patch_file"
  git apply --index "$patch_file"
  git diff --cached --check
  git diff --cached --stat
  test "$(git write-tree)" = f5ded46f5f46e22917a21f6e93aecd33161061ee
  echo "Дерево проверено"
)
```

Ожидается изменение четырёх файлов, 14 добавленных и 2 удалённых строки. Просмотрите результат через `git -C ../math-research diff --cached`. Для установки скопируйте подготовленную папку без `.git` в отдельный каталог [скиллов Codex](https://developers.openai.com/codex/skills/). Сохраните имя `math-research`. При наличии одноимённого скилла сначала сравните версии.

## Откат тестовой копии

До коммита, из того же корня `research-skills`, для копии без других изменений выполните обратное применение. Если вы выбрали другое имя каталога, замените `../math-research` ниже.

```sh
(
  set -eu
  patch_file="$PWD/patches/math-research/research-workflow.patch"
  cd ../math-research
  test "$(git write-tree)" = f5ded46f5f46e22917a21f6e93aecd33161061ee
  git diff --quiet
  git update-index --refresh
  git apply --reverse --index --check "$patch_file"
  git apply --reverse --index "$patch_file"
  test -z "$(git status --porcelain)"
  echo "Исходная версия восстановлена"
)
```

Откат затрагивает только тестовую копию. Для другой ревизии проверьте, какие изменения уже приняты в исходный проект, и заново сравните результат.
