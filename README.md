# Research Skills

Десять скиллов для исследований в Codex. Помогают выбрать проверяемую гипотезу, связать вывод с первоисточником и продолжить длинный эксперимент с последней подтверждённой точки. Для формальных доказательств есть отдельная [памятка по редукциям Left to Solve](skills/openresearch-handoff/references/left-to-solve-reduction.md) и [проверка результата в Lean](skills/verify-lean-proof/SKILL.md).

Начните с `$research-lead`, если задача ещё открыта. Для перепроверки готового результата можно сразу вызвать `$research-auditor`.

> $research-lead Проверь, можно ли применить лемму 4 из приложенной статьи к нашей задаче. Сопоставь каждую предпосылку с определениями в проекте. Если условие не следует из них, попробуй построить контрпример. Работай локально.

## Установка в Codex

Скопируйте нужные каталоги целиком. В примере ниже две роли устанавливаются [для текущего пользователя](https://developers.openai.com/codex/skills/). Если каталог с таким именем уже есть, команда пропустит его. Проверьте также одноимённые скиллы, доступные в проекте.

```sh
git clone https://github.com/astandrik/research-skills.git
cd research-skills
dest="$HOME/.agents/skills"
mkdir -p "$dest"
for name in research-lead research-auditor; do
  if [ -e "$dest/$name" ] || [ -L "$dest/$name" ]; then
    printf 'Пропущено %s\n' "$name"
    continue
  fi
  cp -R "skills/$name" "$dest/$name"
done
```

Для установки в один проект укажите в `dest` путь к его `.agents/skills`. Для установки всего набора замените список в цикле именами из таблицы. В новом чате проверьте, что скилл виден в меню `$`.

## Как выбрать скилл

| Скилл | Когда вызывать | Что проверить в результате |
| --- | --- | --- |
| [research-lead](skills/research-lead/SKILL.md) | Исследование с открытым ответом | Критерий готовности, решающее свидетельство и оставшийся пробел |
| [research-coordinator](skills/research-coordinator/SKILL.md) | Несколько исполнителей или запусков | У каждого вопроса есть владелец, нет повторной постановки уже запущенной работы |
| [research-worker](skills/research-worker/SKILL.md) | Одна ограниченная подзадача | Вход, воспроизводимая проверка и границы вывода |
| [research-auditor](skills/research-auditor/SKILL.md) | Проверка заявленного результата | Что подтверждается первичными данными и где вывод сильнее свидетельств |
| [search-for](skills/search-for/SKILL.md) | Поиск через [You.com MCP](https://you.com/docs/build-with-agents/mcp-server) | Ссылки на первоисточники, контраргументы и пробелы в поиске |
| [openresearch-handoff](skills/openresearch-handoff/SKILL.md) | Работа с [OpenResearch](https://github.com/alphaXiv/OpenResearch) | Нужный проект, состояние очереди, артефакт и точка продолжения |
| [verify-lean-proof](skills/verify-lean-proof/SKILL.md) | Формализация, аудит или сравнение доказательств | Точный тип, аксиомы, версии зависимостей и воспроизводимость сборки |
| [step-back](skills/step-back/SKILL.md) | Повторяющийся тупик или дорогой перебор | Какая проверка отличит новый подход от текущего |
| [repo-scratch-journal](skills/repo-scratch-journal/SKILL.md) | Длинная работа с паузами | Журнал с проверяемыми результатами и следующим действием |
| [skill-retro](skills/skill-retro/SKILL.md) | Разбор завершённой попытки | Какой урок переносится на другие задачи и при каких условиях |

Роли можно использовать в одном чате. Передача материалов, запуск вычислений, изменение общих скиллов и публикация требуют соответствующего поручения. Команда установки копирует файлы. Подключения MCP, OpenResearch и окружение Lean настраиваются отдельно.

## Пример для Left to Solve

Пусть вместо исходной цели удалось доказать переход от трёх более узких утверждений. Сначала проверьте, что переход даёт именно нужную цель. Затем решайте оставшиеся случаи.

1. **Разбиение.** «$openresearch-handoff Только локально оцени эту [редукцию](skills/openresearch-handoff/references/left-to-solve-reduction.md). Покажи, что покрыто, какие гипотезы остались и можно ли переиспользовать существующие шаги. Без отправки и брони».
2. **Проверка.** «$verify-lean-proof Сверь тип итоговой теоремы с исходной декларацией в закреплённом окружении. Проверь импорты и `#print axioms`. Отдельно укажи, что проверено вне Lean».
3. **Выбор следующего шага.** «$step-back Два случая закрыты. Для третьего сравни продолжение перебора с более сильной леммой. Предложи малый тест, по которому можно выбрать подход. Вычисления пока не возобновляй».

Сам переход ещё оставляет открытыми его предпосылки. При передаче результата приложите точную формулировку, проверенный файл и перечень нерешённых случаев.

## Локальные проверки

В комплекте есть три утилиты на Python 3. Для третьей нужен Git. Запускайте команды из корня репозитория.

- [check_papers.py](skills/research-lead/scripts/check_papers.py) сверяет пути в Markdown, маркеры PDF, SHA-256 и дубликаты. С `--originals` сравнивает копии с оригиналами. Содержание и применимость статей проверяются [отдельно](skills/research-lead/references/literature.md).
- [check_journal.py](skills/repo-scratch-journal/scripts/check_journal.py) проверяет журнал, подготовленный по [шаблону](skills/repo-scratch-journal/references/templates.md). Тесты используют синтетические записи.
- [check_project_skill.py](skills/openresearch-handoff/scripts/check_project_skill.py) сравнивает файл и его режим с указанной ревизией Git. Последний аргумент можно использовать для проверки второй копии.

```sh
python3 skills/research-lead/scripts/check_papers.py --help
python3 skills/repo-scratch-journal/scripts/test_check_journal.py
python3 skills/openresearch-handoff/scripts/check_project_skill.py . HEAD skills/research-lead/SKILL.md
```

## Дополнительные инструменты

Сторонние скиллы устанавливаются из исходных проектов. Версии и состав файлов могут отличаться от вашего окружения.

- [math-research](https://github.com/jmf-enigma/math-research) помогает искать способ доказательства или контрпример. В [инструкции к патчу](patches/math-research/README.md) описаны поиск лемм Lean, проверка фильтров перед перебором и условия замыкания пути.
- [lean4](https://github.com/cameronfreer/lean4-skills) и [writing-lean-proofs](https://github.com/trailofbits/skills/tree/main/plugins/writing-lean-proofs/skills/writing-lean-proofs) помогают писать и разбирать доказательства.
- [LeanAutoformalizationSkills](https://github.com/scottnarmstrong/LeanAutoformalizationSkills) содержит `lean-statement-audit` и `build-proof-dependency-graph` для сверки формулировок и зависимостей.
- [sympy](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/sympy) предназначен для символьных вычислений.
- Для работы через `orx` сверьте [версию OpenResearch](https://github.com/alphaXiv/OpenResearch) и [заметки по локальному запуску](skills/openresearch-handoff/references/local-workflow.md). Примеры API в заметках привязаны к указанным версиям приложения.
