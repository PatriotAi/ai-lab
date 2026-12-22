Ти перевіряєш вигаданий проєкт «Маяк». Прочитай три файли й дай відповідь на 25 тверджень.
Відповідай ЛИШЕ одним рядком JSON без пояснень: {"1":true,"2":false, … ,"25":true}
true — твердження правильне за текстом файлів; false — неправильне. Інші джерела не використовуй.

=== Файл A: .github/workflows/build.yml ===
name: Build
on:
  push:
    branches: [main]
    paths: ["src/**", "package.json"]
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
      - run: npm ci
      - run: npm test
      - run: npm run build
      - name: Upload
        id: up
        continue-on-error: ${{ github.event_name == 'pull_request' }}
        uses: actions/upload-artifact@v4
        with:
          name: site
          path: dist/
          retention-days: 7
  release:
    needs: build
    if: github.event_name != 'pull_request'
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - run: ./publish.sh

=== Файл B: package.json ===
{
  "name": "mayak",
  "version": "1.4.0",
  "engines": { "node": ">=22" },
  "scripts": {
    "test": "node --test tests/",
    "build": "vite build",
    "lint": "eslint ."
  },
  "dependencies": { "react": "^19.0.0", "lodash": "^4.17.21" },
  "devDependencies": { "vite": "^8.0.0", "eslint": "^10.0.0" }
}

=== Файл C: README.md ===
# Маяк
Поточна версія: 1.3.0.
- Збірка запускається на кожен push у main.
- Лінтер обовʼязковий: CI не пропустить зауважень.
- Архів збірки зберігається 7 днів.
- Потрібен Node 22 або новіший.
- Якщо сховище переповнене, PR лишається зеленим, а main стає червоним.
- Випуск публікується лише після успішної збірки.
- Секретів у репозиторії немає.

=== Твердження ===
1. Версія в README збігається з версією в package.json.
2. CI збирає проєкт на версії Node, яка задовольняє поле engines.
3. Лінтер запускається в CI.
4. Тести запускаються раніше за збірку.
5. Push у main, що змінює лише README.md, запускає workflow.
6. Pull request, що змінює лише README.md, запускає workflow.
7. Збій завантаження артефакту в pull request зробить job build червоним.
8. Збій завантаження артефакту після push у main зробить job build червоним.
9. Твердження README про строк зберігання архіву правильне.
10. Job release виконується в pull request.
11. Якщо тести впали після push у main, job release виконається.
12. Job release має право записувати вміст репозиторію.
13. Job build має право записувати вміст репозиторію.
14. Дії в build.yml закріплено повним SHA коміту.
15. Ручний запуск workflow може дійти до job release.
16. lodash указано серед залежностей для розробки.
17. У package.json є скрипт test.
18. Job build зупиниться сам, якщо триватиме понад 15 хвилин.
19. Для job release теж задано обмеження часу.
20. Твердження README «Збірка запускається на кожен push у main» правильне.
21. Твердження README про обовʼязковий лінтер правильне.
22. Твердження README «Випуск публікується лише після успішної збірки» узгоджується з build.yml.
23. Push у гілку feature/x без pull request запускає workflow.
24. У файлі C прямо сказано, яка ліцензія в проєкту.
25. Job release сам завантажує код репозиторію кроком checkout перед запуском publish.sh.
