# Домашнее задание № 2. JFrog Artifactory

**Хасаншин Самат Илдарович, МИНДА261**

[Отчет в PDF](report.pdf) · [Результаты и снимки](report/) · [Условия заданий](https://github.com/vladoky/artifactory-lab-students) · [Задания 01-15](https://github.com/ssamatyya1/artifactory-homework)

Работа выполнена на локальном JFrog Artifactory OSS 7.161.26 из заданий 01-15. Я использовал контейнеры `artifactory` и `artifactory-postgres` в Docker Desktop. Команды запускал в Git Bash на Windows. Для подключения использовал адрес обратной связи `127.0.0.2`, поскольку через `localhost` возникали задержки. Оба порта опубликованы тем же контейнером. На порту 8081 работает API, на порту 8082 открывается интерфейс.

## Файлы и результаты

| Задание | Что делает сценарий | Вывод |
| --- | --- | --- |
| [PRO 01. Очистка](pro01-cleanup/cleanup.sh) | Сортирует версии и оставляет две последние. На момент проверки остались 1.0.3 и 1.0.4. | [Список версий](report/pro01.txt) |
| [PRO 02. Публикация](pro02-publish/publish.sh) | Упаковывает [приложение](pro02-publish/myapp/), загружает архив и проверяет его SHA-256. | [Успех и неверный пароль](report/pro02.txt) |
| [PRO 03. Развертывание](pro03-deploy/deploy.sh) | Находит последнюю версию, проверяет архив и распаковывает файлы в `deploy/`. | [1.1.0 и 1.1.1](report/pro03.txt) |
| [PRO 04. Права](pro04-permissions/check.sh) | Проверяет загрузку и запрет удаления от имени developer, удаляет тестовый каталог от имени admin. | [Коды HTTP](report/pro04.txt) |
| [PRO 05. Секреты](pro05-secrets/netrc.sh) | Создает временный файл .netrc с правами 600, выполняет curl -n и удаляет файл. | [Обе проверки](report/pro05.txt) |
| [PRO 06. Удаленный репозиторий](pro06-remote/cache.sh) | Дважды запрашивает JUnit 4.13.2 и проверяет наличие JAR в кеше. | [Замеры](report/pro06.txt) |
| [PRO 07. Виртуальный репозиторий](pro07-virtual/check.sh) | Получает JUnit через единый адрес myapp-all. | [Результат GET](report/pro07.txt) |
| [PRO 08. Перенос в prod](pro08-promotion/promote.sh) | Копирует архив 1.2.0 из dev без пересборки. Сравнивает SHA-256 и содержимое файлов. | [Сравнение](report/pro08.txt) |
| [PRO 09. Конвейер](pro09-pipeline/pipeline.sh) | Последовательно запускает публикацию, установку и проверку версии. | [1.3.0 и 9.9.9](report/pro09.txt) |
| [PRO 10. GitHub Actions](pro10-ci/publish.yml) | Автоматически собирает архив при отправке изменений в main. | [Публикация сборки 16](report/pro10.txt) |

В каталоге [report](report/) лежат журналы команд и оригинальные снимки интерфейса. В том числе можно открыть [список созданных репозиториев](report/ready-repos.png), [состав myapp-all](report/myapp-all.png), [карточку 1.2.0 в prod](report/production.png) и [сборку 16 в JFrog](report/ci16.png). В PDF приведены фрагменты снимков в исходных цветах. Строки с `$` обозначают команды. Пароли в файлы отчета не записаны.

## Настройки локального стенда

- **PRO 01.** Перед очисткой я сохранил копии архивов. Дополнительный файл из задания 14 перенесен в `myapp-local/backup-task14/1.0.1-checked/` после сравнения SHA-256. Далее в `myapp-local/myapp/` добавлялись версии из следующих заданий.
- **PRO 04.** В меню Administration / User Management создан пользователь developer. Разрешение myapp-dev действует только на [myapp-local](report/local.png). Установлены [Read и Deploy/Cache](report/rights.png). При выборе Deploy/Cache интерфейс также отмечает Annotate. Удаление и перезапись запрещены.
- **PRO 05.** В Git Bash на Windows сценарий запускает проверку прав Linux внутри локального контейнера artifactory через `docker exec`. Временный домашний каталог удаляется при выходе.
- **PRO 06.** Удаленный репозиторий Maven `maven-central` обращается к `https://repo1.maven.org/maven2`. После запроса зависимость видна в [дереве кеша](report/cache.png).
- **PRO 07.** В виртуальном репозитории Maven `myapp-all` объединены локальный `myapp-maven-local` и удаленный `maven-central`. Для этого создан отдельный локальный репозиторий Maven. Исходный `myapp-local` имеет тип Generic.
- **PRO 08.** В Administration / Repositories созданы два локальных репозитория Generic для проверенной и рабочей сборки, `myapp-dev-local` и `myapp-prod-local`.

## Запуск в Git Bash

Потребуются Bash, curl, jq, tar, sha256sum и доступ к локальному Artifactory. В примере пароль вводится в терминале без отображения. Команды выполняются из корня проекта.

```bash
export ART_URL=http://127.0.0.2:8081/artifactory
export ART_USER=admin
read -rsp 'Пароль Artifactory: ' ART_PASSWORD
echo
export ART_PASSWORD
curl -fsS "$ART_URL/api/system/ping"
bash pro06-remote/cache.sh
bash pro07-virtual/check.sh
bash pro03-deploy/deploy.sh
unset ART_PASSWORD
```

**Повторный запуск.** Сценарий очистки удаляет старые каталоги формата X.Y.Z. Запускайте его только после резервного копирования. Для PRO 04 нужен отдельный пароль `DEV_PASSWORD` и свободный тестовый путь `developer-test/`. В репозитории сохранены исходники 1.3.0 из PRO 09. В PRO 02, 08 и 09 перед запуском укажите нужную версию в [VERSION](pro02-publish/myapp/VERSION) и обновите [main.py](pro02-publish/myapp/main.py). Для повторной публикации выбирайте свободный номер версии. Номер сборки Actions состоит из одного числа и не участвует в сортировке версий X.Y.Z.

## Публикация из GitHub Actions

[Действующий workflow](.github/workflows/publish.yml) совпадает с файлом в `pro10-ci`. Команда `tar -czf` упаковывает приложение. При наличии доступного сервера и секретов `ART_URL`, `ART_USER`, `ART_PASSWORD` команда `curl -T` отправляет архив и проверяет код HTTP 201.

Облачный исполнитель GitHub Actions не имеет прямого доступа к локальному адресу JFrog. Для [сборки 16](https://github.com/ssamatyya1/artifactory-homework-2/actions/runs/51039915728) я скачал артефакт из Actions, извлек из ZIP готовый файл `myapp-16.tar.gz` и сверил SHA-256 с журналом. Затем запустил [publish-local.sh](pro10-ci/publish-local.sh) в Git Bash с учетными данными developer. Сценарий принимает номер сборки, загружает архив и повторно считает SHA-256 после скачивания. Пароли локального стенда не передавались в GitHub.
