# ML Reading Room

Чтение фундаментальных статей по ML постранично: текст, вопросы в формате IELTS Academic Reading с проверкой и объяснениями, личный список слов. Статический сайт (PWA) для GitHub Pages.

- `index.html` — всё приложение (без сборки и зависимостей)
- `content/index.json` — список статей и план чтения
- `content/<paper>.json` — текст страниц, вопросы, ключи, объяснения, цитаты-доказательства
- `build_turing.py` — собирает `content/turing-1950.json` из PDF (`pdftotext`) и вопросов
- `sw.js`, `manifest.webmanifest`, `icons/` — офлайн и установка на главный экран

Данные пользователя (слова, результаты) хранятся в браузере и по желанию синхронизируются в `progress.json` приватного репозитория через GitHub API (fine-grained токен с доступом Contents: Read and write только к этому репозиторию).

После изменения `index.html` увеличь `VERSION` в `sw.js`.
