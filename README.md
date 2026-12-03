# Платформа онлайн-обучения (DRF API) <img width="137" height="41" alt="Skypro" src="https://github.com/user-attachments/assets/ac708293-d4d3-4222-980d-a89643052ae0" />

REST API для платформы онлайн-обучения на базе **Django** и **Django REST Framework**. Реализованы кастомная модель пользователя с авторизацией по `email`, CRUD для курсов, уроков и пользователей, валидация ссылок на внешние видеоресурсы, подписка на обновления курсов, пагинация, история платежей с фильтрацией, интеграция с платёжной системой **Stripe** (создание сессии оплаты и проверка её статуса), интерактивная документация API (**Swagger / ReDoc**), аутентификация по **JWT-токенам**, разграничение прав доступа и полное тестовое покрытие всех эндпоинтов с проверкой через `coverage`.

---

## Основной функционал

* **Аутентификация и регистрация (JWT):**
  * Регистрация новых пользователей (`POST /register/`) с проверкой уникальности `email` и безопасным хешированием пароля (`set_password`).
  * Получение пары токенов `access` и `refresh` (`POST /login/`) и обновление токена (`POST /token/refresh/`) на базе `djangorestframework-simplejwt`.
  * Все эндпоинты API закрыты для неавторизованных пользователей по умолчанию (`IsAuthenticated`), кроме `/register/`, `/login/`, `/token/refresh/`, `/swagger/` и `/redoc/`.
* **Интерактивная документация API (Swagger / ReDoc):**
  * Подключена библиотека `drf-yasg` для автоматической генерации спецификации OpenAPI и интерактивной документации по адресам `/swagger/`, `/redoc/` и `/swagger.json`.
  * Настроена схема авторизации `Bearer Token` (`SWAGGER_SETTINGS`) для тестирования защищённых эндпоинтов прямо из интерфейса Swagger UI.
  * Для нестандартных эндпоинтов (`POST /courses/subscribe/` и `GET /payments/status/<session_id>/`) добавлено ручное описание параметров запроса, примеров ответов и кодов ошибок через декоратор `@swagger_auto_schema`.
* **Разграничение прав доступа и роли:**
  * **Владелец (`owner`):** при создании курса или урока текущий пользователь автоматически назначается его владельцем (`perform_create`). Обычный пользователь видит в списке и может просматривать, редактировать и удалять только свои курсы и уроки (`IsOwner`).
  * **Модератор (группа `moders`):** видит и может просматривать и редактировать любые курсы и уроки (`IsModer`), но не может создавать новые или удалять существующие объекты.
  * **Защита профилей пользователей:** любой авторизованный пользователь может просматривать список и профили других пользователей, но при просмотре чужого профиля скрываются `last_name`, `payments` и пароль (`UserPublicSerializer`). Редактирование (`PUT`/`PATCH`) и удаление (`DELETE`) профиля разрешено только его владельцу (`IsCurrentUser`).
* **Учебные материалы, валидация, подписки и пагинация:**
  * Полный CRUD для курсов (`ModelViewSet`) и уроков (`GenericAPIView`) с выводом количества уроков (`lessons_count`), статуса подписки текущего пользователя (`is_subscribed`) и вложенного списка уроков в курсе.
  * **Валидация видеоссылок (`YoutubeValidator`):** при создании и редактировании уроков допускаются ссылки только на ресурс `youtube.com` (`400 Bad Request` при указании стороннего источника).
  * **Подписка на обновления курса (`Subscription`):** эндпоинт `POST /courses/subscribe/` позволяет пользователю оформить или отменить подписку на выбранный курс (`"подписка добавлена"` / `"подписка удалена"`).
  * **Постраничная пагинация (`MaterialsPagination`):** реализован пагинатор для списков курсов и уроков (`page_size = 5`, поддержка параметра запроса `?page_size=`, ограничение `max_page_size = 50`).
* **Платежи, фильтрация и интеграция со Stripe:**
  * История платежей (`GET /payments/`) с фильтрацией по курсу (`paid_course`), уроку (`paid_lesson`), способу оплаты (`payment_method`) и сортировкой по дате (`payment_date`).
  * **Оплата через Stripe (`POST /payments/create/`):** взаимодействие с платёжным шлюзом вынесено в сервисные функции (`users/services.py`: создание продукта, цены в копейках и платёжной сессии Stripe Checkout). При создании платежа в модели `Payment` автоматически сохраняются идентификатор сессии (`session_id`) и ссылка на оплату (`payment_link`).
  * **Проверка статуса платежа (`GET /payments/status/<session_id>/`):** получение актуального статуса платёжной сессии (`status`, `payment_status`, `amount_total`, `currency`) из Stripe по идентификатору сессии.
* **Полное тестирование и покрытие кода:**
  * Написаны юнит- и интеграционные API-тесты (`APITestCase`) для **всех эндпоинтов проекта** (`materials` и `users`): CRUD курсов и уроков, валидатор ссылок, подписки, регистрация, JWT-токены, управление профилем и фильтрация платежей, с замером покрытия через `coverage` (покрытие бизнес-логики 91–100%).

---

## Технологический стек

* Python 3.12+
* Django / Django REST Framework
* djangorestframework-simplejwt
* drf-yasg (Swagger / ReDoc)
* stripe (интеграция платёжной системы)
* django-filter
* Pillow
* coverage
* PostgreSQL / SQLite
* Poetry

---

## Установка и запуск проекта

1. **Клонируйте репозиторий и перейдите в директорию проекта:**
   ```bash
   git clone <URL_вашего_репозитория>
   cd 32.2_Django_DZ
   ```

2. **Установите зависимости через Poetry:**
   ```bash
   poetry install
   ```

3. **Настройте переменные окружения:**
   Создайте файл `.env` в корне проекта на основе `.env.sample` и заполните `SECRET_KEY`, `DEBUG`, параметры подключения к БД и секретный тестовый ключ Stripe (`STRIPE_API_KEY=sk_test_...`).

4. **Примените миграции базы данных:**
   ```bash
   poetry run python manage.py migrate
   ```

5. **Загрузите фикстуру группы модераторов (`moders`) и тестовые платежи:**
   ```bash
   poetry run python manage.py loaddata users/fixtures/groups.json
   poetry run python manage.py loaddata payments_fixture.json
   ```

6. **Создайте суперпользователя (при необходимости) и запустите сервер:**
   ```bash
   poetry run python manage.py createsuperuser
   poetry run python manage.py runserver
   ```

* Главная страница API: http://127.0.0.1:8000
* Административная панель Django: http://127.0.0.1:8000/admin/
* Документация Swagger UI: http://127.0.0.1:8000/swagger/
* Документация ReDoc: http://127.0.0.1:8000/redoc/

---

## Тестирование и проверка покрытия (Coverage)

1. **Запуск всех автотестов с замером покрытия:**
   ```bash
   poetry run coverage run --source='.' manage.py test
   ```

2. **Вывод отчета о покрытии в консоль:**
   ```bash
   poetry run coverage report
   ```

3. **Генерация и сохранение HTML-отчета о покрытии (`htmlcov/index.html`):**
   ```bash
   poetry run coverage html
   ```

---

## Основные эндпоинты API

### Документация API
* `GET /swagger/` — интерактивная документация Swagger UI
* `GET /redoc/` — документация в формате ReDoc
* `GET /swagger.json` / `GET /swagger.yaml` — схема спецификации OpenAPI

### Авторизация и пользователи
* `POST /register/` — регистрация нового пользователя (`AllowAny`)
* `POST /login/` — получение JWT-токенов `access` и `refresh` (`AllowAny`)
* `POST /token/refresh/` — обновление `access`-токена (`AllowAny`)
* `GET /users/` — список пользователей (публичные данные без фамилии и платежей)
* `GET /users/<id>/` — просмотр профиля (полные данные для владельца, сокращенные для остальных)
* `PUT / PATCH /users/<id>/` — редактирование профиля (только владелец профиля)
* `DELETE /users/delete/<id>/` — удаление профиля (только владелец профиля)

### Курсы, уроки, подписки и платежи
* `GET / POST /courses/` — список курсов с пагинацией (своих или всех для модератора) и создание курса (запрещено модераторам)
* `GET / PUT / PATCH / DELETE /courses/<id>/` — просмотр (с полем `is_subscribed`), редактирование и удаление курса (удаление запрещено модераторам)
* `POST /courses/subscribe/` — добавление или удаление подписки текущего пользователя на обновления курса (в теле запроса передается `{"course_id": <id>}`)
* `GET /lessons/` — список уроков с пагинацией (поддерживает `?page=` и `?page_size=`)
* `POST /lessons/create/` — создание урока с валидацией ссылки на `youtube.com` (запрещено модераторам)
* `GET /lessons/<id>/` — просмотр урока
* `PUT / PATCH /lessons/update/<id>/` — редактирование урока
* `DELETE /lessons/delete/<id>/` — удаление урока (только владелец)
* `GET /payments/` — список платежей (поддерживает `?paid_course=`, `?paid_lesson=`, `?payment_method=`, `?ordering=-payment_date`)
* `POST /payments/create/` — создание нового платежа и генерация ссылки на оплату через Stripe (`session_id`, `payment_link`)
* `GET /payments/status/<session_id>/` — проверка статуса платёжной сессии Stripe по её идентификатору

---

## Структура проекта

```text
32.2_Django_DZ/                     # 32.2 Корневая директория проекта (платформа онлайн-обучения на DRF с документацией Swagger/ReDoc и оплатой через Stripe)
│
├── config/                         # 30.1 Главная конфигурационная папка проекта Django
│   ├── __init__.py                 # 30.1 Инициализация пакета конфигурации проекта
│   ├── asgi.py                     # 30.1 Асинхронный интерфейс веб-сервера
│   ├── settings.py                 # 32.2 Настройки проекта: подключен drf_yasg, настроены SWAGGER_SETTINGS (Bearer Auth) и загрузка STRIPE_API_KEY
│   ├── urls.py                     # 32.2 Главный файл маршрутизации (добавлены пути документации /swagger/, /redoc/ и выгрузки схемы /swagger<format>/)
│   └── wsgi.py                     # 30.1 Синхронный интерфейс веб-сервера
│
├── materials/                      # 30.1 Приложение «Учебные материалы» (Курсы, уроки и подписки)
│   ├── migrations/                 # 32.1 Папка миграций приложения в базе данных
│   │   ├── 0001_initial.py                      # 30.1 Начальная миграция создания моделей Course и Lesson
│   │   ├── 0002_course_owner_lesson_owner.py    # 31 Миграция добавления поля owner в модели Course и Lesson
│   │   ├── 0003_subscription.py                 # 32.1 Миграция создания модели подписки Subscription с уникальным ограничением
│   │   └── __init__.py             # 30.1 Инициализация пакета миграций приложения materials
│   ├── __init__.py                 # 30.1 Инициализация пакета приложения materials
│   ├── admin.py                    # 32.1 Регистрация Course, Lesson и Subscription в админке с фильтрацией
│   ├── apps.py                     # 30.1 Конфигурация приложения materials
│   ├── models.py                   # 32.1 Модели БД: Course, Lesson (с owner) и модель подписки Subscription (уникальность пары user и course)
│   ├── paginators.py               # 32.1 Класс постраничной пагинации MaterialsPagination (page_size, page_size_query_param, max_page_size)
│   ├── serializers.py              # 32.1 Сериализаторы DRF: LessonSerializer (с YoutubeValidator) и CourseSerializer (с полем is_subscribed)
│   ├── tests.py                    # 32.1 Автотесты APITestCase (LessonTestCase и SubscriptionTestCase) для проверки CRUD уроков, прав и подписок
│   ├── urls.py                     # 32.1 Маршруты API (DefaultRouter для курсов, Generic-уроки и эндпоинт подписки courses/subscribe/)
│   ├── validators.py               # 32.1 Кастомный валидатор YoutubeValidator для проверки ссылок на ресурс youtube.com
│   └── views.py                    # 32.2 Контроллеры курсов, уроков и подписки SubscriptionAPIView (с ручным описанием параметров/ответов через @swagger_auto_schema)
│
├── users/                          # 30.1 Приложение «Пользователи» (Кастомная модель, профиль, авторизация и платежи)
│   ├── fixtures/                   # 31 Директория для хранения фикстур приложения users
│   │   └── groups.json             # 31 Выгруженная фикстура группы модераторов (moders)
│   ├── management/                 # 30.2 Пакет для пользовательских management-команд Django
│   ├── migrations/                 # 32.2 Папка миграций пользователей в базе данных
│   │   ├── 0001_initial.py                                                      # 30.1 Начальная миграция создания модели пользователя
│   │   ├── 0002_alter_user_options_remove_user_username_user_avatar_and_more.py # 30.1 Миграция настройки авторизации по email и доп. полей профиля
│   │   ├── 0003_payment.py                                                      # 30.2 Миграция создания модели платежей Payment
│   │   ├── 0004_payment_payment_link_payment_session_id_and_more.py             # 32.2 Миграция добавления полей session_id и payment_link в модель Payment
│   │   └── __init__.py                                                          # 30.1 Инициализация пакета миграций приложения users
│   ├── __init__.py                 # 30.1 Инициализация пакета приложения users
│   ├── admin.py                    # 30.2 Регистрация моделей User и Payment в административной панели Django
│   ├── apps.py                     # 30.1 Конфигурация приложения users
│   ├── models.py                   # 32.2 Модели User и Payment (добавлены поля session_id и payment_link для хранения данных оплаты Stripe)
│   ├── permissions.py              # 32.1 Кастомные классы прав доступа: IsModer (с has_object_permission), IsOwner и IsCurrentUser
│   ├── serializers.py              # 31 Сериализаторы UserRegisterSerializer, UserSerializer, UserPublicSerializer и PaymentSerializer
│   ├── services.py                 # 32.2 Сервисные функции интеграции со Stripe (create_stripe_product, create_stripe_price, create_stripe_session)
│   ├── tests.py                    # 32.1 Автотесты APITestCase (AuthTestCase, UserProfileTestCase, PaymentTestCase) для всех эндпоинтов users
│   ├── urls.py                     # 32.2 Маршруты JWT-токенов, CRUD пользователей, списка платежей и создания оплаты payments/create/
│   └── views.py                    # 32.2 Контроллеры CRUD пользователей, списка платежей и создания платежа через Stripe (PaymentCreateAPIView)
│
├── htmlcov/                        # 32.1 Сохраненный HTML-отчет о проверке покрытия кода тестами (coverage html)
├── media/                          # 30.1 Динамическая папка проекта (Загружаемые медиафайлы)
├── .coverage                       # 32.1 Служебный файл с результатами замера покрытия тестами
├── .env.sample                     # 32.2 Шаблон файла с переменными окружения (добавлена переменная STRIPE_API_KEY)
├── .gitignore                      # 30.1 Список файлов и папок, игнорируемых системой Git
├── manage.py                       # 30.1 Главный управляющий скрипт Django-проекта
├── payments_fixture.json           # 30.2 Фикстура с выгруженными тестовыми данными модели Payment
├── pyproject.toml                  # 32.2 Конфигурационный файл Poetry со списком зависимостей (добавлены drf-yasg и stripe)
├── poetry.lock                     # 32.2 Зафиксированные версии установленных библиотек Poetry
└── README.md                       # 32.2 Документация проекта с описанием интерактивной документации API (Swagger/ReDoc) и оплаты через Stripe

```
### Основные команды
#### 30.1 инициализируем новый проект Poetry в текущей директории (если pyproject.toml еще не создан)
poetry init -n

#### 30.1 устанавливаем Django, Django REST Framework и библиотеку Pillow через Poetry
poetry add django djangorestframework pillow

#### 30.1 создаем новый Django-проект с именем config внутри виртуального окружения Poetry
poetry run django-admin startproject config .

#### 30.1 создаем приложение users для модели кастомного пользователя
poetry run python manage.py startapp users

#### 30.1 создаем приложение materials для моделей курса и урока
poetry run python manage.py startapp materials

#### 30.1 запускаем тестовый сервер Django через Poetry для проверки работоспособности проекта
poetry run python manage.py runserver

#### 30.1 генерируем файлы миграций для созданных моделей в приложениях users и materials
poetry run python manage.py makemigrations

#### 30.1 применяем все миграции и создаем таблицы в базе данных
poetry run python manage.py migrate

#### 30.2 запускаем кастомную команду для наполнения таблицы платежей тестовыми данными
poetry run python manage.py fill_payments

#### 30.2 выгружаем данные платежей напрямую в файл payments_fixture.json
poetry run python -Xutf8 manage.py dumpdata users.Payment --indent 2 -o payments_fixture.json

#### 30.2 устанавливаем библиотеку django-filter через Poetry для фильтрации и сортировки в DRF
poetry add django-filter

#### 31 устанавливаем библиотеку djangorestframework-simplejwt для работы с JWT-токенами
poetry add djangorestframework-simplejwt

#### 31 создаем директорию fixtures внутри приложения users
mkdir users\fixtures

#### 31 выгружаем группы пользователей в fixtures
poetry run python -Xutf8 manage.py dumpdata auth.group --indent 2 -o users/fixtures/groups.json

#### 32.1 устанавливаем библиотеку coverage, через Poetry
poetry add --group dev coverage

#### 32.1 Запускаем все тесты с подсчетом покрытия
poetry run coverage run --source='.' manage.py test

#### 32.1 выводим таблицу покрытия в терминал
poetry run coverage report

#### 32.1 Сохраните результат проверки покрытия в HTML-папку htmlcov/ (и/или в файл coverage_report.txt для сдачи ДЗ):bash
poetry run coverage html

#### 32.2 устанавливаем библиотеку drf-yasg для генерации интерактивной документации Swagger и ReDoc
poetry add drf-yasg

#### 32.2 устанавливаем библиотеку stripe для интеграции платежной системы
poetry add stripe
