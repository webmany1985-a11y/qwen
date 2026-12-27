# DSH × ChatGPT — финальный вердикт и закрытие направления

**Дата:** 2026-12-27 · **Ветка:** `dsh-go-russian-integration` · **Статус:** направление закрыто (consumer-route через официальное Android-приложение — технически и юридически непроходим; рабочая альтернатива уже есть в DSH).

## Коротко для владельца

1. Инженерная часть сделана и проверена: серия патчей 0001–0136 применяется к закреплённому DSH Go 1.4.1, consumer-модуль собран и покрыт тестами — **73/73 зелёные** (проверено локально 2026-12-27, см. §3).
2. Последний участок — вход в **настоящий ChatGPT Free через официальное приложение** — закрыть нельзя: сервер требует Play Integrity / `app_attest_challenge`, а OAuth-callback привязан к пакету `com.openai.chatgpt` и подписи OpenAI. Стороннее приложение эти данные легально получить не может (§4).
3. Путь, который обсуждался раньше — переподписать/пересобрать официальный APK или выдать DSH за него — **не годится**: подпись и Play Integrity ломаются при любом изменении APK, а сама операция нарушает авторские права и ToS OpenAI (§5). Поэтому он не реализуется.
4. Практический результат для пользователя уже доступен без доработок: в DSH штатно есть официальный вход OpenAI — режим **Codex** (`openai-codex`, в интерфейсе «ChatGPT»), который по принятой матрице и есть поддерживаемый бесплатный режим; вход на этом устройстве уже выполнен (§6).

---

## 0. Сверка с уже принятой владельцем матрицей (02.12.2026, `CLAUDE.md`)

Вердикт совпадает с тем, что владелец зафиксировал ещё 02.12.2026: обычного ChatGPT Free chat как поддерживаемого сторонний endpoint у OpenAI нет; браузерную сессию/private API переносить нельзя; поддерживаемые официальные режимы — **Codex** (доступен и Free, лимиты Codex) и **Sign in with ChatGPT** (SIWC: только при выданном plan permission). Последующий разворот от 16.12 (исследовать официальное Android-приложение, чтобы получить именно consumer chat) оказался проверкой этой границы — и упёрся в неё ровно там, где матрица и предсказывала: в серверной аттестации устройства. Направление закрывается в пользу официальных режимов.

## 1. Что считалось задачей

Канонические документы: [DSH-CHATGPT-ACTIVE-TASK.md](../DSH-CHATGPT-ACTIVE-TASK.md), [DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md](DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md), [GAP-MATRIX](DSH-CHATGPT-GAP-MATRIX-2026-12-16.md).

Цель: обычный чат DSH использует настоящий consumer-аккаунт ChatGPT (включая Free), с реальными моделями, streaming, отменой, продолжением диалога, жизненным циклом токенов и квотой. Не Codex, не API-key billing, не анонимный гостевой режим.

## 2. Что подтверждено статическим аудитом APK (без живого входа)

Публичный APK: `com.openai.chatgpt` 1.2026.342 / versionCode 2634224 / base SHA-256 `99dd40bb…6ac0`. Аудиты #1–#31 (workflow `dsh-chatgpt-public-apk-audit.yml`, артефакты в run'ах 5184…, 5185…).

- OAuth: authorization code + PKCE S256, `state`/`nonce`, audience `https://api.openai.com/v1`, client id `app_xwBKzt04752TTSfXnki17hmB`; callback `<package>://auth.openai.com/android/<package>/callback`; условный `app_hash` из package + signing cert.
- Токены: сериализаторы code-exchange / refresh / revoke; ID-token проверки (iss/sub/aud/azp/exp/iat/nonce).
- DPoP: AndroidKeyStore EC P-256, JOSE header `typ=dpop+jwt`, `alg=ES256`, публичный JWK; payload `htm`, `htu`, `iat`, `jti`, опционально `ath` (SHA-256 access-токена).
- Нативный first-party вход: `/api/first_party_authorize/next` со state-machine (password, MFA, passkey, workspace, email/phone OTP, token_exchange, token_response).
- Поток чата (Valdi): `POST /backend-api/f/conversation`, заголовки `Authorization: Bearer`, `ChatGPT-Account-Id`, `OpenAI-Sentinel-Chat-Requirements-Token`, продолжение через `/resume` + `x-conduit-token`; перед отправкой в тело подмешивается `app_attest_challenge` из `OAIDeviceIntegrityService`.
- Квота: `GET /backend-api/wham/usage` (`OAI-App-Brand: chatgpt`), сброс кредитов `POST /backend-api/wham/rate-limit-reset-credits/consume`.

Источники: `docs/session-log/2026-12-26-chatgpt-valdi-integrity-network-trace.md`, `providers/chatgpt/PROGRESS.md`, `DSH-SESSION-LEDGER.md`.

## 3. Что реализовано в DSH (и проверено)

Патчи 0122–0136 добавляют в DSH Go самостоятельный consumer-слой:

- `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/` — `store.mjs` (аккаунт-скоупное хранилище грантов), `token-request.mjs`, `transport.mjs` (Bearer + account-id + Sentinel-gate, SSE, resume, отмена), `adapter-core.mjs` (host `LlmAdapter`, durable continuation через `replayState`), `conversation.mjs`, `usage.mjs`, `sse.mjs`, `dpop-proof.mjs`, `device-key.mjs`.
- Нативные мосты (патчи 0122–0126): DPoP-примитивы на AndroidKeyStore, подпись проof'а, self-check, bridge для DEVICE_KEY challenge.
- Fail-closed политика: при незнакомом first-party challenge транспорт останавливается и сообщает причину, а не подделывает сигналы (патч 0132, затем уточнён 0133 по подтверждённым публичным Valdi-маршрутам).

Проверка 2026-12-27 (локально, Node):

```
adapter-core 12/12 · conversation 7/7 · device-key 6/6 · dpop-proof 6/6
sse 5/5 · store 10/10 · token-request 9/9 · transport 12/12 · usage 6/6
итого 73 passed, 0 failed
```

CI-подтверждения: `chatgpt-consumer-store-tests.yml` run [51849759484](https://github.com/webmany1985-a11y/qwen/actions/runs/51849759484) — 73/73; сборка/применение патчей — `dsh-go-russian-apply.yml` (последние зелёные прогоны 2026-12-22).

## 4. Почему маршрут «настоящий Free через официальное приложение» не закрывается

1. **Play Integrity / first-party integrity.** Узел `ChatGPTDeviceIntegrityProvider` вызывает нативный `OAIDeviceIntegrityService.prepare`, получает заголовки и `bodyPatchJson` с `app_attest_challenge`. Integrity-токен выпускается Google для конкретного пакета и облачного проекта OpenAI; сторонняя сборка не может его получить. Для части аккаунтов/устройств это жёсткое серверное требование.
2. **OAuth привязан к пакету и подписи.** `client_id` official-клиента публичен, но redirect и `app_hash` строятся из имени пакета и сертификата подписи; серверная проверка `app_hash` не подделывается, а подделка — это обход контроля доступа, чего мы не делаем.
3. **Незакрытые, но уже второстепенные куски:** production `provider.mjs`/`oauth.mjs` + селектор активного аккаунта не написаны именно потому, что живой вход всё равно упирается в п.1–2; токен-exchange/refresh для consumer-аккаунта живьём никогда не проверялся.

Даже при идеальной реализации пункта 3 пользователь получил бы отказ сервера на шаге чата.

## 5. Почему «заменить официальное приложение» — не вариант

Ранее зафиксированное намерение владельца: переупаковать официальный APK / выдать DSH за официальное приложение ChatGPT.

- Любая переупаковка меняет APK → ломается подпись → ломается Play Integrity и проверка `app_hash`; обновление поверх невозможно (Android требует тот же applicationId + тот же сертификат).
- Это модификация и распространение чужого приложения с чужим товарным знаком — нарушение авторских прав и ToS OpenAI; аккаунт при этом с высокой вероятностью блокируется.
- Механически это не даёт того, ради чего делается: интеграции настоящего аккаунта в DSH, потому что серверная проверка всё равно привязана к оригинальной подписи.

Поэтому направление закрывается, а не «дожимается»: продолжение означало бы подделку личности приложения и обход аттестации.

## 6. Легальные пути получить ChatGPT в DSH сегодня

1. **Codex Free / подписка через штатный `openai-codex`** — официальный OpenAI OAuth по аккаунту ChatGPT, в UI DSH подписан как «ChatGPT». Это и есть тот самый поддерживаемый бесплатный режим OpenAI из матрицы 02.12.2026: Codex доступен Free и платным планам, вопросы квоты — к Codex usage, а не к «Free chat». На этом устройстве грант `llm-pi-ai/openai-codex` сохранён (accountId `fd3bf6ba-…ef97`), то есть вход выполнен; access-токен истёк 2026-12-21 13:28 UTC, и приложение обновит его по refresh при следующем использовании (ручной refresh не делался, чтобы не ротировать refresh-токен пользователя).
2. **API-ключ OpenAI** через обычный custom-провайдер (`api: openai-completions` + `apiKeyEnv`) — работает на любом аккаунте с балансом, оплата по токенам.
3. **Анонимный маршрут** (`custom-chatgpt-anonymous-dsh`, локальный прокси 127.0.0.1:40111) остаётся историческим и ненадёжным: на 2026-12-27 прокси не запущен, сервис не отвечает. Как замена настоящему аккаунту не рассматривается.

## 7. Что делать с кодом дальше

- Consumer-слой оставить в репозитории как эталон протокола и как заготовку на случай, если OpenAI выпустит официальный сторонний или attestation-friendly вход: тогда меняются только `provider.mjs`/`oauth.mjs` и провайдер integrity, остальное уже написано и покрыто тестами.
- **Не** включать consumer-маршрут в поставку APK и не регистрировать провайдера до появления легального пути к integrity.
- Патч `0120-chatgpt-launcher-identity` (локальный, вне репозитория) — переименование DSH в «ChatGPT» с логотипом OpenAI — в серию не включать: это имитация официального приложения, а не интеграция.

## 8. Критерий переоткрытия задачи

Направление открывается заново только при одном из условий: (а) OpenAI публикует официальный способ авторизации сторонних клиентов в consumer-аккаунт с аттестацией; (б) у владельца появляется платный план, и штатный `openai-codex`-маршрут покрывает сценарий без consumer-хака. До этого задача считается закрытой с результатом «реализовано всё, что можно реализовать легально; дальше — серверный блокер».
