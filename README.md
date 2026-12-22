# Домашнее задание № 2. JFrog Artifactory

Хасаншин Самат Илдарович, группа МИНДА261.

[Отчет в PDF](report.pdf) · [Результаты проверок](report/) · [Условия заданий](https://github.com/vladoky/artifactory-lab-students) · [Первое ДЗ](https://github.com/ssamatyya1/artifactory-homework)

## Структура работы

| Задание | Что выполняет решение |
|---|---|
| [PRO 01](pro01-cleanup/cleanup.sh) | Удаляет старые числовые версии myapp, сохраняя две последние. Перед запуском проверьте адрес хранилища. |
| [PRO 02](pro02-publish/publish.sh) | Создает архив из main.py и VERSION, проверяет HTTP 201 и SHA-256 после скачивания. |
| [PRO 03](pro03-deploy/deploy.sh) | Выбирает последнюю версию по номеру, проверяет архив и устанавливает файлы в deploy. |
| [PRO 04](pro04-permissions/) | Создает учетную запись developer и разрешение myapp-dev. Проверяет загрузку и запрет удаления. |
| [PRO 05](pro05-secrets/netrc.sh) | Проверяет curl -n с временным .netrc, не меняя домашний каталог пользователя. |
| [PRO 06](pro06-remote/cache.sh) | Сравнивает время двух запросов JUnit 4.13.2 и проверяет наличие файла в кеше. |
| [PRO 07](pro07-virtual/check.sh) | Скачивает JUnit через виртуальный myapp-all. |
| [PRO 08](pro08-promotion/promote.sh) | Копирует готовый архив 1.2.0 из dev в prod и сопоставляет два файла побайтно. |
| [PRO 09](pro09-pipeline/pipeline.sh) | Объединяет публикацию и развертывание с проверкой версии. |
| [PRO 10](.github/workflows/publish.yml) | Упаковывает приложение на каждый push в main, сохраняет архив и отправляет его в Artifactory. [Копия для задания](pro10-ci/publish.yml). |

## Повторная проверка

Откройте [Проверка Artifactory OSS](https://github.com/ssamatyya1/artifactory-homework-2/actions/workflows/lab.yml) в разделе Actions и выберите **Run workflow**. Для запуска нужны права на запись. Без них можно изучить готовые результаты по ссылкам ниже или запустить проверку в своей копии репозитория. Стенд создается на чистой машине Ubuntu. [Docker Compose](docker-compose.yml) запускает PostgreSQL и Artifactory OSS. [setup.sh](setup.sh) и [configure.py](configure.py) используют стандартные [дескрипторы конфигурации JFrog](https://docs.jfrog.com/installation/docs/artifactory-configuration-descriptors). Пароли стенда создаются на один запуск. Адрес localhost принадлежит временной машине. После завершения проверки сервер удаляется.

[lab.sh](lab.sh) выполняет задания по порядку. Он готовит номера версий, проверяет отказы при неверном пароле, отсутствии ART_PASSWORD и запросе неподготовленной версии 9.9.9. [capture.py](capture.py) сохраняет снимки кеша в артефакт запуска.

Для общего сервера задайте три секрета репозитория. Укажите ART_URL до /artifactory без завершающего слеша, ART_USER и ART_PASSWORD. При отсутствии всех трех значений pro10 использует изолированный учебный сервер. Частичная конфигурация считается ошибкой.

Локальные Bash-сценарии используют curl, jq, tar и GNU coreutils. В pro02 номер переданного релиза должен совпадать с pro02-publish/myapp/VERSION. Приложение в [pro02-publish/myapp](pro02-publish/myapp/) взято из task06 первого ДЗ. В main.py хранится код, в VERSION - номер релиза. Проверка lab.sh меняет эти файлы только в рабочей копии на временной машине. Сценарий очистки применяйте только к предназначенному для нее хранилищу.


### Запуск в Git Bash

Для локального запуска нужны работающий сервер, настроенный репозиторий myapp-local и программа jq в PATH. Пример для публикации текущей версии из файла VERSION в учебное хранилище приведен ниже. Переменная PASSWORD должна быть задана в этом же сеансе.

```bash
export ART_URL=http://localhost:8081/artifactory
export ART_USER=admin
export ART_PASSWORD="${PASSWORD:?Задайте PASSWORD в текущем сеансе}"
curl -fsS "$ART_URL/api/system/ping"
bash pro02-publish/publish.sh "$(cat pro02-publish/myapp/VERSION)"
bash pro03-deploy/deploy.sh
```

Перед запуском PRO 09 с аргументом 1.3.0 подготовьте в myapp исходники той же версии. В автоматической проверке это делает функция prepare в lab.sh. Не запускайте PRO 01 на постоянном хранилище с нужными архивами.

## Права доступа в PRO 04

[ui.py](pro04-permissions/ui.py) открывает веб-интерфейс Artifactory в Chrome на машине GitHub Actions. В разделе User Management сценарий создает пользователя `developer` и разрешение `myapp-dev` для `myapp-local`. Выбраны Read и Deploy/Cache. При этом Artifactory автоматически отметил Annotate. Право Delete/Overwrite остается выключенным, чтобы при ошибке сборки можно было вернуться к предыдущему выпуску.

[check.sh](pro04-permissions/check.sh) от имени `developer` загружает файл `developer-test/test.txt` и пытается его удалить. Ожидаемые ответы - HTTP 201 и HTTP 403. После проверки администратор удаляет тестовый каталог. На общем сервере для публикации лучше использовать отдельного пользователя с ограниченными правами. Для создания и очистки временного стенда используется администратор.

## Подтверждение результатов

- [Запуск заданий PRO 01-09](https://github.com/ssamatyya1/artifactory-homework-2/actions/runs/51031933206)
- [PRO 10. Успешная публикация myapp-2.tar.gz](https://github.com/ssamatyya1/artifactory-homework-2/actions/runs/50901493566/job/157122853015)
- [Репозиторий для разрешения myapp-dev](report/local.png)
- [Права developer](report/rights.png)
- [Дерево кеша в Artifactory](report/cache.png)

В папке report файлы pro01.txt - pro10.txt содержат выдержки из журналов GitHub Actions. В отчете они открыты в браузере на темном фоне. Полные исходные файлы доступны по ссылкам в таблице.
