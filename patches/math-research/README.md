# Изменения для math-research

[Патч](research-workflow.patch) меняет четыре Markdown-файла скилла [math-research](https://github.com/jmf-enigma/math-research) на базе [коммита 00ea96c](https://github.com/jmf-enigma/math-research/tree/00ea96c98f32f83c0d7b3227ffd5e16c365fd81e). Все скрипты, примеры и остальные файлы сохраняются из исходной версии. Автор исходного скилла — Mingfei Jiang, © 2026. См. [лицензию MIT](LICENSE).

## Что изменится

| Задача | Какую проверку добавляет патч | Где |
| --- | --- | --- |
| Найти недостающую лемму Lean | Сначала проверить проект и закреплённый Mathlib. Затем искать по математической формулировке в [formal-math](https://github.com/anthropics/formal-math), сверить гипотезы и порядок кванторов. В ссылке закрепить коммит и проверить диапазон строк. | `SKILL.md`, `references/external-proof-pattern-scan.md` |
| Исключить семейство случаев | До масштабирования перебора попытаться построить пример, проходящий фильтр. Проверить границы и условия замыкания. Отдельно обосновать перенос из модели в исходную задачу. | `references/tool-assisted-proof-patterns.md` |
| Доказать момент первого выхода или замыкание пути | Нарушение условия на шаге K даёт оценку сверху. Для равенства исключить все более ранние выходы. При повторе меток проверить совпадение самих граничных состояний. | `references/representation-witness.md` |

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
  git apply --index --check "$patch_file"
  git apply --index "$patch_file"
  git diff --cached --check
  git diff --cached --stat
  test "$(git write-tree)" = 4a291045c9ab239bf3321a0c64ebbc118145b61b
  echo "Дерево проверено"
)
```

Ожидается изменение четырёх файлов, 12 добавленных и 2 удалённых строки. Просмотрите результат через `git -C ../math-research diff --cached`. Для установки скопируйте подготовленную папку без `.git` в отдельный каталог [скиллов Codex](https://developers.openai.com/codex/skills/). Сохраните имя `math-research`. При наличии одноимённого скилла сначала сравните версии.

## Откат тестовой копии

До коммита, из того же корня `research-skills`, для копии без других изменений выполните обратное применение. Если вы выбрали другое имя каталога, замените `../math-research` ниже.

```sh
(
  set -eu
  patch_file="$PWD/patches/math-research/research-workflow.patch"
  cd ../math-research
  test "$(git write-tree)" = 4a291045c9ab239bf3321a0c64ebbc118145b61b
  git diff --quiet
  git apply --reverse --index --check "$patch_file"
  git apply --reverse --index "$patch_file"
  test -z "$(git status --porcelain)"
  echo "Исходная версия восстановлена"
)
```

Откат затрагивает только тестовую копию. Для другой ревизии проверьте, какие изменения уже приняты в исходный проект, и заново сравните результат.
