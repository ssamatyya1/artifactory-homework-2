# Домашнее задание № 2. JFrog Artifactory

**Хасаншин Самат Илдарович, МИНДА261**

[Отчет в PDF](report.pdf) · [Результаты и снимки](report/) · [Условия заданий](https://github.com/vladoky/artifactory-lab-students) · [Задания 01-15](https://github.com/ssamatyya1/artifactory-homework)

В заданиях PRO 01-10 я автоматизировал публикацию и развертывание приложения `myapp`. Я проверил выбор последней версии и права пользователя `developer`. Затем убедился, что в prod попадает тот же архив, который я проверил в dev.

Я продолжил работу на локальном стенде из заданий 01-15. В Docker Desktop использовал контейнеры `artifactory` и `artifactory-postgres`. Репозитории и права настраивал в интерфейсе JFrog Artifactory OSS 7.161.26, а сценарии запускал из Git Bash на Windows.

## Что я сделал

| Задание и файл | Что я проверил | Результат |
| --- | --- | --- |
| [PRO 01. Очистка](pro01-cleanup/cleanup.sh) | Отсортировал пять версий и оставил две последние. | [1.0.3 и 1.0.4](report/pro01.txt) |
| [PRO 02. Публикация](pro02-publish/publish.sh) | Упаковал [приложение](pro02-publish/myapp/), загрузил архив и сверил SHA-256. Повторил запрос с неверным паролем. | [HTTP 201 и 401](report/pro02.txt) |
| [PRO 03. Развертывание](pro03-deploy/deploy.sh) | Дважды запустил установку без указания версии. После новой публикации проверил файл `deploy/VERSION`. | [1.1.0 и 1.1.1](report/pro03.txt) |
| [PRO 04. Права](pro04-permissions/check.sh) | Загрузил файл от имени developer и попробовал его удалить. Затем удалил тестовый каталог от имени admin. | [HTTP 201, 403 и 204](report/pro04.txt) |
| [PRO 05. Секреты](pro05-secrets/netrc.sh) | Проверил запуск с переменной окружения и без нее. Через `curl -n` получил список репозиториев. | [Вывод команд](report/pro05.txt) |
| [PRO 06. Удаленный репозиторий](pro06-remote/cache.sh) | Дважды скачал JUnit 4.13.2 и нашел JAR в кеше. | [4,621933 с и 0,080342 с](report/pro06.txt) |
| [PRO 07. Виртуальный репозиторий](pro07-virtual/check.sh) | Получил тот же файл через единый адрес `myapp-all`. | [HTTP 200](report/pro07.txt) |
| [PRO 08. Перенос в prod](pro08-promotion/promote.sh) | Перенес архив 1.2.0 из dev без пересборки. Сравнил контрольные суммы и сами файлы. | [SHA-256 и сравнение через cmp](report/pro08.txt) |
| [PRO 09. Конвейер](pro09-pipeline/pipeline.sh) | Опубликовал и установил 1.3.0. Затем проверил, как скрипт обрабатывает запрос неподготовленной версии 9.9.9. | [Оба запуска](report/pro09.txt) |
| [PRO 10. GitHub Actions](pro10-ci/publish.yml) | Настроил автоматическую сборку при push в main. Готовый архив передал в локальный JFrog из Git Bash. | [Публикация сборки 16](report/pro10.txt) |

В каталоге [report](report/) я сохранил журналы Git Bash и оригинальные снимки интерфейса. В PDF я включил фрагменты снимков в исходных цветах. Для иллюстрации команд сделал снимки сохраненных журналов, открытых в браузере. Строки со знаком `$` обозначают команды.

## Как я настроил Artifactory

### Версии и права доступа

Перед очисткой я сохранил резервные копии архивов. Файл из задания 14 скопировал в `myapp-local/backup-task14/1.0.1-checked/`. После сверки SHA-256 удалил старый каталог. Сразу после очистки в `myapp-local/myapp/` остались версии 1.0.3 и 1.0.4. Позже я добавил туда версии из следующих заданий.

В меню Administration / User Management я создал пользователя `developer` и разрешение `myapp-dev`. Ограничил его действие репозиторием [myapp-local](report/local.png). На вкладке Users выбрал [Read и Deploy/Cache](report/rights.png). Интерфейс автоматически добавил Annotate. Право Delete/Overwrite я оставил выключенным, чтобы при ошибке сборки можно было вернуться к предыдущей версии.

Для проверки `.netrc` я запустил через `docker exec` команду внутри Linux-контейнера `artifactory`. Установил права 600 и проверил доступ через `curl -n`. При выходе скрипт удалил временный файл и каталог.

### Репозитории и перенос сборки

В разделе Administration / Repositories я создал [пять репозиториев](report/ready-repos.png).

- В [maven-central](report/maven-central.png) я указал адрес `https://repo1.maven.org/maven2`. После загрузки JUnit нашел файл в [дереве кеша](report/cache.png).
- В [myapp-all](report/myapp-all.png) объединил локальный `myapp-maven-local` и удаленный `maven-central`. Для этого я создал отдельный локальный репозиторий Maven, поскольку исходный `myapp-local` имеет тип Generic.
- Для переноса версии 1.2.0 создал два локальных репозитория Generic. Сначала опубликовал архив в `myapp-dev-local`, затем перенес его в [myapp-prod-local](report/production.png) и проверил SHA-256.

## Как я запускал сценарии в Git Bash

Я использовал Bash, curl, jq, tar и sha256sum. Команды запускал из корня проекта, пароль вводил без отображения в терминале.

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

В [VERSION](pro02-publish/myapp/VERSION) и [main.py](pro02-publish/myapp/main.py) я оставил версию 1.3.0 из PRO 09. Перед публикацией каждой новой версии я обновлял оба файла. В скриптах очистки и развертывания я учитывал только версии формата X.Y.Z. Номер сборки Actions состоит из одного числа и в эту выборку не попадает.

Для PRO 04 я передавал пароль пользователя developer через отдельную переменную `DEV_PASSWORD` и использовал свободный путь `developer-test/`. В примере выше я не запускаю `cleanup.sh`, так как он удаляет старые версии.

## Как я опубликовал сборку из GitHub Actions

Я поместил [файл сборки](.github/workflows/publish.yml) в каталог `.github/workflows` и сохранил его копию в [pro10-ci](pro10-ci/publish.yml). Для упаковки использовал `tar -czf`. Для общего сервера предусмотрел передачу `ART_URL`, `ART_USER` и `ART_PASSWORD` через GitHub Secrets. Когда эти значения заданы, сценарий загружает архив командой `curl -T` и проверяет код HTTP 201.

У GitHub Actions нет прямого доступа к моему локальному JFrog. Поэтому я скачал результат [сборки 16](https://github.com/ssamatyya1/artifactory-homework-2/actions/runs/51039915728), извлек из ZIP готовый файл `myapp-16.tar.gz` и сверил SHA-256 с журналом сборки. Затем из Git Bash запустил [publish-local.sh](pro10-ci/publish-local.sh) от имени developer. После загрузки проверил SHA-256 и открыл [карточку сборки в JFrog](report/ci16.png). Пароли локального стенда в GitHub не передавал.
