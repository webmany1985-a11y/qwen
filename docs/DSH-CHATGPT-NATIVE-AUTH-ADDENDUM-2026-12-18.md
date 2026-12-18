# DSH — дополнение к checkpoint: нативная авторизация и границы интеграции
Дата фиксации: 2026-12-18
Репозиторий: `webmany1985-a11y/qwen`
Рабочая ветка: `dsh-go-russian-integration`
HEAD перед записью: `6684f6d1e30def38e0fc7c849cfb0b621f3c33a1`
Тип записи: append-only исследовательское дополнение; исходники приложения не меняются.

## 1. Новое поступление результатов JADX

Владелец сообщил, что добор классов завершён: GitHub Actions run `50306772036` успешно прошёл в режиме read-only JADX; скачано и прочитано 8 дополнительных классов. По сообщению владельца дополнен локальный отчёт:

`/sdcard/Download/DSH-Go/DSH-CHATGPT-SUBSTITUTION-VERDICT-2026-12-18.md`

Сам файл в текущей сессии непосредственно не прочитан: он находится на устройстве владельца и не был предоставлен как доступное вложение. Ниже зафиксированы именно переданные владельцем результаты, а не утверждение о независимом чтении полного отчёта. В отчёте владельца добавлен §9 (366 строк), скорректирован §8.4.

### 1.1 Redirect URI привязан к package name

По переданному разбору, `z68.java:27` формирует redirect URI:

`<packageName>://auth.openai.com/android/<packageName>/callback`

URI передаётся в `ib8(str, str2, uri, …)`, где `str = t9h.e`, `str2 = t9h.f` (client id / версия, согласно разбору). Следовательно, package identity участвует в OAuth redirect, а не только в заголовках HTTP. Локальная подстановка redirect URI сама по себе не доказывает, что сервер зарегистрирует или примет такой redirect.

### 1.2 Авторизация — пошаговый автомат с несколькими ветвями

По переданному разбору, `wg8` регистрирует состояния/шаги:
- `login_password`
- `email_otp_verification`
- `mfa_challenge`
- `mfa_enroll`
- `login_passkey`
- `workspace`
- `token_exchange`
- `token_response`
- `error`

`z5j1` / `Auth0WebLogin` — одна из ветвей, а не вся модель авторизации. `o7j1` использует Google Credential Manager с web fallback. Это уточняет архитектуру входа, но не отменяет приоритет исследования основного нативного маршрута.

### 1.3 Minting интеграционных требований ограничен allowlist origin

По переданному разбору, `vmd.java:42` содержит allowlist из трёх путей:
- `/backend-api/conversation`
- `/backend-api/f/conversation`
- `/backend-api/sentinel/chat-requirements`

`vmd.java:43` содержит доверенные домены. Проверка `vmd.D` требует HTTPS, first-party host и пустые path/query/fragment; иначе выбрасывается сообщение:

`Device integrity requires a trusted first-party HTTPS origin.`

Это подтверждает ограничение штатной minting-цепочки по origin. Не обходить проверку и не подменять её результат.

### 1.4 Entitlement в клиенте отражает кэш покупок, не выдаёт права

По переданному разбору, `vmd.l` (примерно строки 1856+) разбирает поля `period_type` (normal/prepaid/intro/trial), `store`, `product_plan_identifier`, `expires_date`; присутствуют предупреждения `[Purchases] - WARN` и `Entitlement %s is no longer active`.

Вывод: клиент анализирует состояние покупок/entitlement из полученных данных. Подмена локального кэша не создаёт серверное право. Состояние Free остаётся серверным состоянием; не трактовать клиентский кэш как механизм повышения тарифа.

### 1.5 Заголовки чата формирует JS-слой

По переданному разбору, `qdx` (`AuthenticatedValdiApiService`):
- получает путь из JS и формирует `/backend-api<path>` (строка около 62);
- передаёт заголовки как есть (около 73–76);
- добавляет `x-openai-use-sheep: 1` при соответствующем флаге.

Это согласуется с ранее зафиксированной картой: `X-Sentinel-Payload` и `x-conduit-token` — входные значения для слоя отправки, а не токены, которые этот транспортный адаптер сам создаёт.

## 2. Уточнённая оценка Sentinel и нативной авторизации

- Sentinel пока нельзя объявлять причиной отказа генерации: прямого серверного доказательства для конкретного отказа нет.
- По переданному разбору, нативная авторизация не сводится к Play Integrity: token/refresh связан с `auth.openai.com/oauth/token` и DPoP; в изученных классах не найдено ссылок на Play Integrity как обязательную часть именно token/refresh. Это не доказывает, что все серверные операции не имеют иных integrity checks.
- Найденные серверные якоря для совместимости — redirect URI, производный от package name, и first-party HTTPS origin для integration minting. Это ограничения серверной регистрации/доверия, а не доказательство конкретного отказа генерации.
- Не смешивать OAuth/DPoP token exchange, Play Integrity/Sentinel minting, entitlement, Conduit prepare и сам POST генерации: это разные слои.

Статус: **Подтверждено в рамках переданного владельцем read-only JADX разбора**. Полный локальный отчёт владельца в этой сессии не прочитан; при дальнейшем анализе сверить с ним при наличии самого файла.

## 3. Сравнительное исследование gpt4free

Исследован immutable snapshot `xtekky/gpt4free`, SHA `23fc2ab28b6d78ae97e1a77b78524171118ba9e0`.

Ключевые файлы:
- `g4f/Provider/needs_auth/OpenaiChat.py`
- `g4f/Provider/needs_auth/OpenaiAccount.py`
- `g4f/Provider/openai/auth.py`
- `g4f/Provider/openai/new.py`
- `g4f/Provider/needs_auth/Gemini.py`
- `g4f/Provider/free/Qwen.py`
- `g4f/Provider/qwen/session.py`
- `g4f/Provider/needs_auth/Claude.py`
- `g4f/Provider/needs_auth/ClaudePlan.py`

Выводы для DSH:
1. `OpenaiChat.py` реализует авторизованный ChatGPT web-маршрут `/backend-api/conversation`; `OpenaiAccount.py` реализует другой маршрут `/backend-api/f/conversation` с отдельной последовательностью requirements → prepare → conduit token → streaming. Это две независимые веб-реализации, а не нативный Android протокол DSH.
2. Обработку SSE (snapshots/deltas), reconciliation текста, управление conversation/message IDs и классификацию ошибок можно использовать как сравнительный материал и источник regression cases, не перенося авторизацию напрямую.
3. `OpenaiAccount.py` получает Conduit в своём жизненном цикле create_authed; это отличается от наблюдавшегося в DSH lazy per-conversation obtain/store. Не унифицировать их без проверки.
4. Qwen session lifecycle (refresh/rotation, concurrency lock, retry после auth failure, запрет тихого guest fallback) полезен как архитектурный ориентир для управления сессией.
5. Gemini browser/CDP login и Claude worker/CLI-маршруты не являются реализацией выбранного DSH ChatGPT-пути.
6. Live end-to-end тесты gpt4free в рамках аудита не проводились; работоспособность на Free/paid аккаунтах не подтверждена.

Решение: использовать gpt4free как сравнительный источник для анализа потокового протокола и regression cases. Не заменять им исследование нативного Android auth и не переносить browser login/guest пути.

## 4. Следующий диагностический шаг — один read-only запрос requirements

Предложенный следующий эксперимент: получить JSON-ответ одного штатного запроса:

`POST /backend-api/sentinel/chat-requirements`

в уже открытой живой Free-сессии владельца. Цель — увидеть реальный серверный ответ requirements и заменить гипотезы фактическим результатом. Это не запрос генерации и не доказательство того, что генерация будет разрешена.

Состояние на момент записи:
- владелец ещё не подтвердил выполнение этого запроса;
- live OpenAI request в рамках этой сессии не отправлялся;
- на телефоне ничего не менялось, APK не собирался и не устанавливался;
- изменение `0120` остаётся незакоммиченным и в CI не попадает.

До явного подтверждения владельца запрос не выполнять и не инициировать его от имени владельца.

Если эксперимент будет подтверждён, фиксировать только:
- метод и endpoint;
- HTTP status;
- безопасные response headers (без cookies, authorization, токенов и персональных идентификаторов);
- JSON response body после удаления секретов/персональных данных;
- время запроса и безопасный correlation/request ID, если он не является секретом;
- связанный этап/контекст запроса, чтобы не спутать requirements с `X-Sentinel-Payload` или ответом генерации.

Не просить владельца присылать сырой HAR или полный сетевой лог с секретами. Не собирать access/refresh tokens, cookies, DPoP proofs/private keys, device secrets или данные аккаунта. Не менять APK, настройки устройства, регион, время, VPN или сеть. Не выполнять challenge bypass и не фабриковать Sentinel.

Интерпретация результата должна быть узкой: JSON requirements показывает, что сервер сообщил для этой сессии на этом этапе. Он сам по себе не устанавливает причину прежнего отказа и не доказывает возможность/невозможность генерации.

## 5. Зафиксированное состояние проекта и следующий шаг

- Ветка проверена перед записью: `dsh-go-russian-integration`.
- HEAD перед записью: `6684f6d1e30def38e0fc7c849cfb0b621f3c33a1`.
- Эта запись — только документация; код приложения, телефон, аккаунт и настройки не затрагивались.
- Run `50306772036` и содержимое §9 локального отчёта зафиксированы как сведения, переданные владельцем; независимое скачивание артефактов run и чтение файла с телефона в этой операции не выполнялись.
- Следующий независимый шаг без live-запроса: продолжать read-only исследование call graph нативной авторизации, JS header assembly и границ origin/redirect по доступным исходникам/артефактам. Live requirements spike — только после подтверждения владельца.

