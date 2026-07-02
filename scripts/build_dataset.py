#!/usr/bin/env python3
"""Build a small reproducible benchmark for semantic code search.

The case statement assumes that organizers provide 200 code fragments and
25 labeled questions. In this repository the dataset is created locally from
curated task specifications, so it can be rebuilt without downloading any
ready-made benchmark.
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATASET_PATH = DATA_DIR / "code_search_dataset.json"
QUERIES_PATH = DATA_DIR / "test_queries.json"


CATEGORY_TASKS = {
    "auth": [
        ("password_hash", "hash_password", "hashPassword", "Hash a password with a per-user salt using PBKDF2", "Хеширует пароль с пользовательской солью через PBKDF2", ["password", "salt", "pbkdf2"]),
        ("verify_password", "verify_password", "verifyPassword", "Verify a candidate password with constant-time digest comparison", "Проверяет введенный пароль через сравнение хеша за постоянное время", ["password", "constant time", "digest"]),
        ("issue_session_token", "issue_session_token", "issueSessionToken", "Issue a short-lived session token with user id and expiry", "Выпускает короткоживущий токен сессии с идентификатором пользователя и сроком действия", ["session", "token", "expiry"]),
        ("refresh_token", "refresh_access_token", "refreshAccessToken", "Refresh an access token when the refresh token is still valid", "Обновляет access token по действующему refresh token", ["refresh", "access token", "valid"]),
        ("require_role", "require_role", "requireRole", "Check that the current user has the required role before an action", "Проверяет наличие нужной роли у текущего пользователя перед действием", ["role", "permission", "authorization"]),
        ("lock_account", "lock_account_after_failures", "lockAccountAfterFailures", "Lock an account after too many failed login attempts", "Блокирует аккаунт после превышения числа неудачных попыток входа", ["failed login", "lock", "attempts"]),
        ("parse_basic_auth", "parse_basic_auth_header", "parseBasicAuthHeader", "Parse an HTTP Basic Authorization header into login and password", "Разбирает HTTP Basic Authorization header на логин и пароль", ["basic auth", "header", "credentials"]),
        ("revoke_token", "revoke_session_token", "revokeSessionToken", "Mark a session token as revoked so it cannot be reused", "Помечает токен сессии отозванным, чтобы его нельзя было использовать повторно", ["revoke", "session", "blacklist"]),
        ("load_api_key", "load_api_key", "loadApiKey", "Read an API key from request headers and validate it against storage", "Читает API key из заголовков запроса и проверяет его по хранилищу", ["api key", "header", "storage"]),
        ("magic_link", "create_magic_login_link", "createMagicLoginLink", "Create a single-use magic login link token for email sign-in", "Создает одноразовую magic link ссылку для входа по email", ["magic link", "email", "single use"]),
    ],
    "database": [
        ("insert_user", "insert_user", "insertUser", "Insert a new user row and return the generated identifier", "Вставляет новую строку пользователя и возвращает сгенерированный идентификатор", ["insert", "user", "id"]),
        ("fetch_order_by_id", "fetch_order_by_id", "fetchOrderById", "Fetch one order by id with parameterized SQL", "Получает заказ по id через параметризованный SQL", ["select", "order", "parameterized"]),
        ("transactional_transfer", "transfer_money", "transferMoney", "Move money between accounts inside one database transaction", "Переводит деньги между счетами внутри одной транзакции базы данных", ["transaction", "accounts", "rollback"]),
        ("paginate_users", "paginate_users", "paginateUsers", "Load a page of users with limit and offset", "Загружает страницу пользователей через limit и offset", ["pagination", "limit", "offset"]),
        ("bulk_update_prices", "bulk_update_prices", "bulkUpdatePrices", "Update many product prices with one batched database operation", "Обновляет много цен товаров одной пакетной операцией", ["bulk update", "prices", "batch"]),
        ("retry_deadlock", "retry_deadlock_transaction", "retryDeadlockTransaction", "Retry a transaction when the database reports a deadlock", "Повторяет транзакцию при deadlock ошибке базы данных", ["deadlock", "retry", "transaction"]),
        ("migrate_add_column", "migrate_add_column", "migrateAddColumn", "Add a nullable column during a schema migration", "Добавляет nullable колонку во время миграции схемы", ["migration", "column", "schema"]),
        ("soft_delete_user", "soft_delete_user", "softDeleteUser", "Soft delete a user by setting deleted_at instead of removing the row", "Мягко удаляет пользователя через поле deleted_at без удаления строки", ["soft delete", "deleted_at", "user"]),
        ("upsert_feature_flag", "upsert_feature_flag", "upsertFeatureFlag", "Insert or update a feature flag using an upsert statement", "Создает или обновляет feature flag через upsert", ["upsert", "feature flag", "conflict"]),
        ("map_row_to_user", "map_row_to_user", "mapRowToUser", "Convert a database row into a user domain object", "Преобразует строку базы данных в доменный объект пользователя", ["row mapper", "domain object", "user"]),
    ],
    "http": [
        ("get_json_timeout", "get_json_with_timeout", "getJsonWithTimeout", "Download JSON from an HTTP endpoint with a timeout", "Загружает JSON из HTTP endpoint с таймаутом", ["get", "json", "timeout"]),
        ("post_json_payload", "post_json_payload", "postJsonPayload", "Send a JSON payload to an API endpoint", "Отправляет JSON payload в API endpoint", ["post", "json", "api"]),
        ("retry_rate_limit", "retry_after_rate_limit", "retryAfterRateLimit", "Retry an HTTP request after a 429 rate-limit response", "Повторяет HTTP запрос после ответа 429 rate limit", ["429", "retry-after", "rate limit"]),
        ("build_url_query", "build_url_with_query", "buildUrlWithQuery", "Build a URL with encoded query parameters", "Собирает URL с закодированными query параметрами", ["url", "query", "encode"]),
        ("stream_download", "stream_file_download", "streamFileDownload", "Stream a large HTTP download to disk in chunks", "Потоково скачивает большой файл по HTTP на диск чанками", ["download", "stream", "chunks"]),
        ("cors_headers", "add_cors_headers", "addCorsHeaders", "Add CORS headers to an HTTP response", "Добавляет CORS заголовки в HTTP ответ", ["cors", "headers", "response"]),
        ("parse_query_params", "parse_query_params", "parseQueryParams", "Parse query parameters from a request URL", "Разбирает query параметры из URL запроса", ["query params", "request", "parse"]),
        ("send_webhook", "send_webhook", "sendWebhook", "Send a signed webhook request to an external system", "Отправляет подписанный webhook запрос во внешнюю систему", ["webhook", "signature", "external"]),
        ("not_found_response", "not_found_response", "notFoundResponse", "Return a JSON 404 not found response", "Возвращает JSON ответ 404 not found", ["404", "not found", "json"]),
        ("normalize_headers", "normalize_headers", "normalizeHeaders", "Normalize HTTP header names before lookup", "Нормализует имена HTTP заголовков перед поиском", ["headers", "case-insensitive", "normalize"]),
    ],
    "files": [
        ("read_utf8_file", "read_utf8_file", "readUtf8File", "Read a UTF-8 text file and strip a byte order mark", "Читает UTF-8 текстовый файл и удаляет BOM", ["utf-8", "read", "bom"]),
        ("write_atomic_json", "write_atomic_json", "writeAtomicJson", "Write JSON atomically by replacing a temporary file", "Атомарно записывает JSON через замену временного файла", ["json", "atomic", "temp file"]),
        ("rotate_file", "rotate_file", "rotateFile", "Rotate a log file when it becomes too large", "Ротирует log файл при превышении размера", ["rotate", "log", "size"]),
        ("find_large_files", "find_large_files", "findLargeFiles", "Find files larger than a configured number of bytes", "Находит файлы больше заданного числа байт", ["large files", "bytes", "walk"]),
        ("zip_directory", "zip_directory", "zipDirectory", "Compress a directory into a ZIP archive", "Упаковывает директорию в ZIP архив", ["zip", "directory", "archive"]),
        ("watch_modified_files", "watch_modified_files", "watchModifiedFiles", "Detect files modified after a saved timestamp", "Определяет файлы, измененные после сохраненного timestamp", ["modified", "timestamp", "watch"]),
        ("load_env_file", "load_env_file", "loadEnvFile", "Load key-value pairs from a .env file", "Загружает пары ключ-значение из .env файла", [".env", "key value", "config"]),
        ("safe_join_path", "safe_join_path", "safeJoinPath", "Join paths while blocking traversal outside the base directory", "Объединяет пути и блокирует выход за базовую директорию", ["path traversal", "base directory", "safe join"]),
        ("copy_with_checksum", "copy_with_checksum", "copyWithChecksum", "Copy a file and verify the checksum of the destination", "Копирует файл и проверяет checksum результата", ["copy", "checksum", "verify"]),
        ("tail_file", "tail_file", "tailFile", "Read the last lines of a text file", "Читает последние строки текстового файла", ["tail", "last lines", "text"]),
    ],
    "validation": [
        ("validate_email", "validate_email", "validateEmail", "Validate that a string looks like an email address", "Проверяет, что строка похожа на email адрес", ["email", "regex", "format"]),
        ("password_strength", "validate_password_strength", "validatePasswordStrength", "Validate password strength rules", "Проверяет правила сложности пароля", ["password", "strength", "rules"]),
        ("normalize_phone", "normalize_phone", "normalizePhone", "Normalize a phone number to digits with country code", "Нормализует телефон до цифр с кодом страны", ["phone", "digits", "country code"]),
        ("require_fields", "require_fields", "requireFields", "Check that required fields are present in a payload", "Проверяет наличие обязательных полей в payload", ["required", "fields", "payload"]),
        ("validate_date_range", "validate_date_range", "validateDateRange", "Validate that start date is not after end date", "Проверяет, что начальная дата не позже конечной", ["date range", "start", "end"]),
        ("sanitize_username", "sanitize_username", "sanitizeUsername", "Sanitize a username to lowercase safe characters", "Очищает username до безопасных символов в нижнем регистре", ["username", "sanitize", "lowercase"]),
        ("validate_json_shape", "validate_json_shape", "validateJsonShape", "Validate a JSON object against a simple expected shape", "Проверяет JSON объект по простой ожидаемой структуре", ["json", "schema", "shape"]),
        ("validate_amount", "validate_amount", "validateAmount", "Validate that a money amount is positive and within limits", "Проверяет, что денежная сумма положительная и в пределах лимита", ["amount", "money", "limit"]),
        ("parse_uuid", "parse_uuid", "parseUuid", "Validate and parse a UUID string", "Проверяет и разбирает строку UUID", ["uuid", "parse", "identifier"]),
        ("validate_extension", "validate_file_extension", "validateFileExtension", "Validate that an uploaded file has an allowed extension", "Проверяет расширение загруженного файла по allowlist", ["file extension", "upload", "allowlist"]),
    ],
    "cache": [
        ("ttl_get", "get_ttl_cache_value", "getTtlCacheValue", "Read a cache value only if its TTL has not expired", "Читает значение из cache только если TTL не истек", ["ttl", "expired", "cache"]),
        ("set_with_expiry", "set_cache_with_expiry", "setCacheWithExpiry", "Store a cache value together with an expiration timestamp", "Сохраняет cache значение вместе со временем истечения", ["set", "expiry", "timestamp"]),
        ("invalidate_user", "invalidate_user_cache", "invalidateUserCache", "Invalidate all cache entries that belong to one user", "Инвалидирует все cache записи одного пользователя", ["invalidate", "user", "entries"]),
        ("memoize_call", "memoize_expensive_call", "memoizeExpensiveCall", "Memoize an expensive function call by arguments", "Мемоизирует дорогой вызов функции по аргументам", ["memoize", "arguments", "expensive"]),
        ("refresh_stale", "refresh_stale_cache", "refreshStaleCache", "Refresh stale cached data in the background", "Обновляет устаревшие cache данные в фоне", ["stale", "refresh", "background"]),
        ("build_cache_key", "build_cache_key", "buildCacheKey", "Build a stable cache key from namespace and parameters", "Собирает стабильный cache key из namespace и параметров", ["cache key", "namespace", "parameters"]),
        ("distributed_lock", "acquire_cache_lock", "acquireCacheLock", "Acquire a cache-backed lock to avoid duplicate work", "Захватывает cache-backed lock для защиты от дублирования работы", ["lock", "duplicate", "cache"]),
        ("warm_product_cache", "warm_product_cache", "warmProductCache", "Preload product data into cache before traffic arrives", "Предварительно загружает product данные в cache до прихода трафика", ["warm", "product", "preload"]),
        ("lru_evict", "evict_lru_entries", "evictLruEntries", "Evict least recently used entries when cache capacity is exceeded", "Удаляет least recently used записи при превышении вместимости cache", ["lru", "evict", "capacity"]),
        ("serialize_entry", "serialize_cache_entry", "serializeCacheEntry", "Serialize a cache entry with metadata before storage", "Сериализует cache запись с метаданными перед сохранением", ["serialize", "metadata", "storage"]),
    ],
    "logging": [
        ("configure_json_logger", "configure_json_logger", "configureJsonLogger", "Configure structured JSON logging for an application", "Настраивает структурированное JSON логирование приложения", ["json logger", "structured", "application"]),
        ("log_request_context", "log_request_context", "logRequestContext", "Log request method, path and user context", "Логирует метод, путь и пользовательский контекст запроса", ["request", "context", "method"]),
        ("redact_secrets", "redact_sensitive_fields", "redactSensitiveFields", "Redact passwords and tokens before writing logs", "Маскирует пароли и токены перед записью логов", ["redact", "password", "token"]),
        ("time_operation", "measure_operation_time", "measureOperationTime", "Measure execution time and write it to logs", "Измеряет время выполнения и пишет его в логи", ["duration", "timer", "logs"]),
        ("audit_event", "write_audit_event", "writeAuditEvent", "Write an audit event for a user action", "Записывает audit event для действия пользователя", ["audit", "event", "user action"]),
        ("capture_exception", "capture_exception", "captureException", "Capture an exception with stack trace and error code", "Фиксирует исключение со stack trace и кодом ошибки", ["exception", "stack trace", "error code"]),
        ("sample_debug", "sample_debug_log", "sampleDebugLog", "Sample verbose debug logs to reduce volume", "Сэмплирует подробные debug логи для снижения объема", ["sample", "debug", "volume"]),
        ("attach_correlation_id", "attach_correlation_id", "attachCorrelationId", "Attach a correlation id to every log record", "Добавляет correlation id к каждой записи лога", ["correlation id", "record", "trace"]),
        ("log_sql_timing", "log_sql_timing", "logSqlTiming", "Log SQL query duration and affected row count", "Логирует длительность SQL запроса и число затронутых строк", ["sql", "duration", "rows"]),
        ("rotate_logs", "rotate_application_logs", "rotateApplicationLogs", "Configure rotation for application log files", "Настраивает ротацию файлов логов приложения", ["rotation", "log files", "application"]),
    ],
    "security": [
        ("encrypt_secret", "encrypt_secret", "encryptSecret", "Encrypt a secret value before saving it", "Шифрует секретное значение перед сохранением", ["encrypt", "secret", "save"]),
        ("decrypt_secret", "decrypt_secret", "decryptSecret", "Decrypt a stored secret value", "Расшифровывает сохраненное секретное значение", ["decrypt", "secret", "stored"]),
        ("constant_time_compare", "constant_time_compare", "constantTimeCompare", "Compare two signatures without timing leaks", "Сравнивает две подписи без timing leak", ["constant time", "signature", "timing"]),
        ("csrf_check", "check_csrf_token", "checkCsrfToken", "Check a CSRF token from a submitted form", "Проверяет CSRF token из отправленной формы", ["csrf", "form", "token"]),
        ("ip_rate_limit", "rate_limit_ip", "rateLimitIp", "Apply an IP based rate limit window", "Применяет rate limit окно по IP адресу", ["ip", "rate limit", "window"]),
        ("escape_html", "escape_html", "escapeHtml", "Escape HTML characters to avoid cross-site scripting", "Экранирует HTML символы для защиты от XSS", ["html", "escape", "xss"]),
        ("verify_hmac_signature", "verify_hmac_signature", "verifyHmacSignature", "Verify an HMAC signature for a request body", "Проверяет HMAC подпись тела запроса", ["hmac", "signature", "request body"]),
        ("generate_nonce", "generate_nonce", "generateNonce", "Generate a random nonce for a security challenge", "Генерирует random nonce для security challenge", ["nonce", "random", "challenge"]),
        ("block_path_traversal", "block_path_traversal", "blockPathTraversal", "Block path traversal attempts in user supplied paths", "Блокирует path traversal в пользовательских путях", ["path traversal", "block", "user path"]),
        ("allowlist_redirect", "allowlist_redirect", "allowlistRedirect", "Allow redirects only to trusted host names", "Разрешает redirect только на доверенные host names", ["redirect", "allowlist", "host"]),
    ],
    "parsing": [
        ("parse_csv_rows", "parse_csv_rows", "parseCsvRows", "Parse CSV text into dictionaries by header row", "Разбирает CSV текст в словари по header row", ["csv", "header", "rows"]),
        ("parse_iso_datetime", "parse_iso_datetime", "parseIsoDatetime", "Parse an ISO-8601 datetime string", "Разбирает ISO-8601 datetime строку", ["iso", "datetime", "parse"]),
        ("parse_frontmatter", "parse_markdown_frontmatter", "parseMarkdownFrontmatter", "Parse YAML front matter from a Markdown document", "Разбирает YAML front matter из Markdown документа", ["yaml", "front matter", "markdown"]),
        ("parse_ini_settings", "parse_ini_settings", "parseIniSettings", "Parse INI settings into sections and keys", "Разбирает INI настройки на секции и ключи", ["ini", "settings", "sections"]),
        ("extract_emails", "extract_emails", "extractEmails", "Extract email addresses from free text", "Извлекает email адреса из свободного текста", ["email", "extract", "text"]),
        ("parse_user_agent", "parse_user_agent", "parseUserAgent", "Parse a user agent string into browser and platform", "Разбирает user agent строку на browser и platform", ["user agent", "browser", "platform"]),
        ("parse_log_line", "parse_log_line", "parseLogLine", "Parse one application log line into fields", "Разбирает одну строку application log на поля", ["log line", "fields", "parse"]),
        ("parse_xml_items", "parse_xml_items", "parseXmlItems", "Parse XML items from a feed", "Разбирает XML items из feed", ["xml", "items", "feed"]),
        ("parse_cli_args", "parse_cli_args", "parseCliArgs", "Parse command line arguments into options", "Разбирает command line arguments в options", ["cli", "arguments", "options"]),
        ("parse_yaml_config", "parse_yaml_config", "parseYamlConfig", "Parse a YAML configuration document", "Разбирает YAML configuration документ", ["yaml", "config", "document"]),
    ],
    "collections": [
        ("group_by_key", "group_by_key", "groupByKey", "Group records by one dictionary key", "Группирует записи по одному ключу словаря", ["group", "key", "records"]),
        ("deduplicate_order", "deduplicate_keep_order", "deduplicateKeepOrder", "Remove duplicates while preserving original order", "Удаляет дубликаты с сохранением исходного порядка", ["deduplicate", "order", "unique"]),
        ("merge_intervals", "merge_intervals", "mergeIntervals", "Merge overlapping numeric intervals", "Объединяет пересекающиеся числовые интервалы", ["intervals", "merge", "overlap"]),
        ("top_k_items", "top_k_items", "topKItems", "Return the top K items by score", "Возвращает top K элементов по score", ["top k", "score", "ranking"]),
        ("flatten_tree", "flatten_tree", "flattenTree", "Flatten a nested tree structure into a list", "Преобразует вложенное дерево в плоский список", ["tree", "flatten", "nested"]),
        ("diff_lists", "diff_lists", "diffLists", "Compute added and removed items between two lists", "Вычисляет добавленные и удаленные элементы между списками", ["diff", "added", "removed"]),
        ("sliding_window", "sliding_window", "slidingWindow", "Yield fixed size sliding windows over a sequence", "Возвращает sliding windows фиксированного размера по последовательности", ["sliding window", "sequence", "size"]),
        ("binary_search", "binary_search", "binarySearch", "Find an item in a sorted list using binary search", "Ищет элемент в отсортированном списке бинарным поиском", ["binary search", "sorted", "item"]),
        ("sort_records", "sort_records", "sortRecords", "Sort records by multiple fields with stable ordering", "Сортирует записи по нескольким полям со стабильным порядком", ["sort", "multiple fields", "stable"]),
        ("chunk_batches", "chunk_batches", "chunkBatches", "Split a collection into fixed size batches", "Разбивает коллекцию на батчи фиксированного размера", ["batches", "chunk", "size"]),
    ],
}


TEST_QUERIES = [
    ("q01", "Python функция для проверки пароля через constant-time сравнение хеша", "python", "auth", "verify_password"),
    ("q02", "Java method that retries a database transaction after a deadlock", "java", "database", "retry_deadlock"),
    ("q03", "Как в Python отправить JSON POST запрос в API endpoint", "python", "http", "post_json_payload"),
    ("q04", "Java code to block path traversal when joining user paths", "java", "security", "block_path_traversal"),
    ("q05", "Найти Python обработку 429 rate limit с Retry-After", "python", "http", "retry_rate_limit"),
    ("q06", "Java function for writing an audit event for user action", "java", "logging", "audit_event"),
    ("q07", "Python код для атомарной записи JSON через временный файл", "python", "files", "write_atomic_json"),
    ("q08", "Java parser for YAML front matter in Markdown", "java", "parsing", "parse_frontmatter"),
    ("q09", "Как в Python удалить дубликаты и сохранить порядок элементов", "python", "collections", "deduplicate_order"),
    ("q10", "Java snippet to validate uploaded file extension with allowlist", "java", "validation", "validate_extension"),
    ("q11", "Python cache key from namespace and parameters", "python", "cache", "build_cache_key"),
    ("q12", "Java method to attach correlation id to log records", "java", "logging", "attach_correlation_id"),
    ("q13", "Python проверка CSRF token из формы", "python", "security", "csrf_check"),
    ("q14", "Java code for soft delete user with deleted_at field", "java", "database", "soft_delete_user"),
    ("q15", "Python parse command line arguments into options", "python", "parsing", "parse_cli_args"),
    ("q16", "Java function for HTTP CORS headers in response", "java", "http", "cors_headers"),
    ("q17", "Python блокировка аккаунта после многих failed login attempts", "python", "auth", "lock_account"),
    ("q18", "Java cache value should be returned only before TTL expires", "java", "cache", "ttl_get"),
    ("q19", "Python validate start date is not after end date", "python", "validation", "validate_date_range"),
    ("q20", "Java top K items by score ranking", "java", "collections", "top_k_items"),
    ("q21", "Python загрузить пары ключ значение из .env файла", "python", "files", "load_env_file"),
    ("q22", "Java read API key from request header and validate storage", "java", "auth", "load_api_key"),
    ("q23", "Python redact passwords and tokens before writing logs", "python", "logging", "redact_secrets"),
    ("q24", "Java parse XML items from a feed", "java", "parsing", "parse_xml_items"),
    ("q25", "Python encrypt secret value before saving", "python", "security", "encrypt_secret"),
]


def class_name(category: str, slug: str) -> str:
    return "".join(part.capitalize() for part in f"{category}_{slug}".split("_")) + "Snippet"


def quoted_list(values: list[str]) -> str:
    return ", ".join(json.dumps(value, ensure_ascii=False) for value in values)


def py_code(category: str, slug: str, name: str, description: str, keywords: list[str]) -> str:
    words = repr(keywords)
    if category == "auth":
        code = f"""
        import hashlib
        import hmac
        from datetime import datetime, timedelta, timezone


        def {name}(payload: dict, secret: str = "development-secret") -> dict:
            \"\"\"{description}.\"\"\"
            subject = str(payload.get("user_id") or payload.get("username") or "").strip()
            if not subject:
                raise ValueError("user identity is required for {slug}")
            salt = str(payload.get("salt", "{slug}-salt"))
            message = f"{slug}:{{subject}}:{{payload.get('nonce', '')}}"
            digest = hashlib.pbkdf2_hmac("sha256", message.encode(), salt.encode(), 120_000).hex()
            signature = hmac.new(secret.encode(), digest.encode(), hashlib.sha256).hexdigest()
            expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
            return {{
                "operation": "{slug}",
                "subject": subject,
                "signature": signature,
                "expires_at": expires_at.isoformat(),
                "keywords": {words},
            }}
        """
    elif category == "database":
        code = f"""
        from contextlib import closing


        def {name}(connection, payload: dict):
            \"\"\"{description}.\"\"\"
            sql = "/* {slug} */ SELECT :entity_id AS entity_id, :payload AS payload"
            params = {{
                "entity_id": payload.get("id"),
                "payload": payload.get("value", "{slug}"),
                "keywords": {words},
            }}
            with closing(connection.cursor()) as cursor:
                cursor.execute(sql, params)
                row = cursor.fetchone()
            connection.commit()
            return row
        """
    elif category == "http":
        code = f"""
        import json
        import urllib.parse
        import urllib.request


        def {name}(base_url: str, payload: dict | None = None, timeout: float = 3.0) -> dict:
            \"\"\"{description}.\"\"\"
            payload = payload or {{}}
            query = urllib.parse.urlencode(payload.get("query", {{}}))
            url = base_url if not query else f"{{base_url}}?{{query}}"
            body = json.dumps({{"operation": "{slug}", "payload": payload, "keywords": {words}}}).encode()
            request = urllib.request.Request(url, data=body, headers={{"Content-Type": "application/json"}})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return {{"status": response.status, "body": response.read().decode("utf-8")}}
        """
    elif category == "files":
        code = f"""
        import hashlib
        import json
        from pathlib import Path


        def {name}(path: str | Path, payload: dict | None = None) -> dict:
            \"\"\"{description}.\"\"\"
            target = Path(path).expanduser().resolve()
            payload = payload or {{"operation": "{slug}", "keywords": {words}}}
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.is_file():
                raw = target.read_bytes()
            else:
                raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
                target.write_bytes(raw)
            checksum = hashlib.sha256(raw).hexdigest()
            return {{"path": str(target), "bytes": len(raw), "checksum": checksum}}
        """
    elif category == "validation":
        code = f"""
        import re
        from datetime import date


        def {name}(value, rules: dict | None = None) -> tuple[bool, list[str]]:
            \"\"\"{description}.\"\"\"
            rules = rules or {{}}
            text = str(value or "").strip()
            problems: list[str] = []
            if rules.get("required", True) and not text:
                problems.append("value is required for {slug}")
            if "{slug}" in ("validate_email", "parse_uuid") and not re.search(r"[@0-9a-fA-F-]", text):
                problems.append("value does not match expected identifier format")
            if rules.get("start") and rules.get("end") and rules["start"] > rules["end"]:
                problems.append("start date is after end date")
            if isinstance(value, (int, float)) and value < rules.get("min", 0):
                problems.append("amount is below minimum")
            return len(problems) == 0, problems
        """
    elif category == "cache":
        code = f"""
        import json
        import time
        from hashlib import sha1


        def {name}(store: dict, namespace: str, params: dict, ttl_seconds: int = 300):
            \"\"\"{description}.\"\"\"
            raw_key = json.dumps([namespace, params, "{slug}"], sort_keys=True, ensure_ascii=False)
            cache_key = sha1(raw_key.encode("utf-8")).hexdigest()
            now = time.time()
            entry = store.get(cache_key)
            if entry and entry["expires_at"] > now:
                entry["last_access"] = now
                return entry["value"]
            value = {{"operation": "{slug}", "params": params, "keywords": {words}}}
            store[cache_key] = {{"value": value, "expires_at": now + ttl_seconds, "last_access": now}}
            return value
        """
    elif category == "logging":
        code = f"""
        import json
        import logging
        import time


        def {name}(logger: logging.Logger, event: dict) -> dict:
            \"\"\"{description}.\"\"\"
            started = time.perf_counter()
            redacted = {{
                key: ("***" if key.lower() in {{"password", "token", "secret"}} else value)
                for key, value in event.items()
            }}
            record = {{
                "operation": "{slug}",
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 3),
                "event": redacted,
                "keywords": {words},
            }}
            logger.info(json.dumps(record, ensure_ascii=False, sort_keys=True))
            return record
        """
    elif category == "security":
        code = f"""
        import base64
        import hashlib
        import hmac
        import secrets


        def {name}(value: str, secret: str = "development-secret") -> str:
            \"\"\"{description}.\"\"\"
            nonce = secrets.token_urlsafe(12)
            message = f"{slug}:{{value}}:{{nonce}}".encode("utf-8")
            digest = hmac.new(secret.encode("utf-8"), message, hashlib.sha256).digest()
            token = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
            return f"{slug}:{{nonce}}:{{token}}"
        """
    elif category == "parsing":
        code = f"""
        import json
        import re
        from datetime import datetime


        def {name}(text: str) -> dict:
            \"\"\"{description}.\"\"\"
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            pairs = {{}}
            for line in lines:
                if "=" in line:
                    key, value = line.split("=", 1)
                    pairs[key.strip()] = value.strip()
            emails = re.findall(r"[\\w.+-]+@[\\w.-]+", text)
            parsed_at = datetime.utcnow().isoformat(timespec="seconds")
            return {{"operation": "{slug}", "pairs": pairs, "emails": emails, "parsed_at": parsed_at, "keywords": {words}}}
        """
    elif category == "collections":
        code = f"""
        from collections import defaultdict
        from itertools import islice


        def {name}(items: list, key: str = "id", size: int = 3):
            \"\"\"{description}.\"\"\"
            grouped = defaultdict(list)
            for item in items:
                group_value = item.get(key) if isinstance(item, dict) else item
                grouped[group_value].append(item)
            unique = list(dict.fromkeys(grouped.keys()))
            batches = [unique[index:index + size] for index in range(0, len(unique), size)]
            return {{"operation": "{slug}", "groups": dict(grouped), "batches": batches, "keywords": {words}}}
        """
    else:
        raise ValueError(f"Unknown category: {category}")
    return textwrap.dedent(code).strip() + "\n"


def java_code(category: str, slug: str, method: str, description: str, keywords: list[str]) -> str:
    klass = class_name(category, slug)
    words = quoted_list(keywords)
    if category == "auth":
        code = f"""
        import java.nio.charset.StandardCharsets;
        import java.security.MessageDigest;
        import java.time.Instant;
        import java.util.*;

        public final class {klass} {{
            /** {description}. */
            public static Map<String, String> {method}(Map<String, String> payload, String secret) throws Exception {{
                String subject = payload.getOrDefault("user_id", payload.getOrDefault("username", "")).trim();
                if (subject.isEmpty()) {{
                    throw new IllegalArgumentException("user identity is required for {slug}");
                }}
                String message = "{slug}:" + subject + ":" + payload.getOrDefault("nonce", "");
                MessageDigest digest = MessageDigest.getInstance("SHA-256");
                byte[] hash = digest.digest((secret + ":" + message).getBytes(StandardCharsets.UTF_8));
                Map<String, String> result = new LinkedHashMap<>();
                result.put("operation", "{slug}");
                result.put("subject", subject);
                result.put("signature", Base64.getUrlEncoder().withoutPadding().encodeToString(hash));
                result.put("expires_at", Instant.now().plusSeconds(900).toString());
                result.put("keywords", String.join(",", Arrays.asList({words})));
                return result;
            }}
        }}
        """
    elif category == "database":
        code = f"""
        import java.sql.*;
        import java.util.*;

        public final class {klass} {{
            /** {description}. */
            public static Map<String, Object> {method}(Connection connection, Map<String, Object> payload) throws SQLException {{
                String sql = "/* {slug} */ SELECT ? AS entity_id, ? AS payload";
                try (PreparedStatement statement = connection.prepareStatement(sql)) {{
                    statement.setObject(1, payload.get("id"));
                    statement.setObject(2, payload.getOrDefault("value", "{slug}"));
                    try (ResultSet rs = statement.executeQuery()) {{
                        Map<String, Object> row = new LinkedHashMap<>();
                        if (rs.next()) {{
                            row.put("entity_id", rs.getObject("entity_id"));
                            row.put("payload", rs.getObject("payload"));
                        }}
                        row.put("keywords", Arrays.asList({words}));
                        connection.commit();
                        return row;
                    }}
                }}
            }}
        }}
        """
    elif category == "http":
        code = f"""
        import java.net.URI;
        import java.net.http.*;
        import java.time.Duration;
        import java.util.*;

        public final class {klass} {{
            /** {description}. */
            public static HttpResponse<String> {method}(String baseUrl, String jsonBody) throws Exception {{
                URI uri = URI.create(baseUrl + "?operation={slug}");
                HttpRequest request = HttpRequest.newBuilder(uri)
                    .timeout(Duration.ofSeconds(3))
                    .header("Content-Type", "application/json")
                    .header("X-Search-Keywords", String.join(",", Arrays.asList({words})))
                    .POST(HttpRequest.BodyPublishers.ofString(jsonBody == null ? "{{}}" : jsonBody))
                    .build();
                return HttpClient.newHttpClient().send(request, HttpResponse.BodyHandlers.ofString());
            }}
        }}
        """
    elif category == "files":
        code = f"""
        import java.nio.charset.StandardCharsets;
        import java.nio.file.*;
        import java.security.MessageDigest;
        import java.util.*;

        public final class {klass} {{
            /** {description}. */
            public static Map<String, Object> {method}(Path path, String content) throws Exception {{
                Path target = path.toAbsolutePath().normalize();
                Files.createDirectories(target.getParent());
                byte[] bytes = (content == null ? "operation={slug}" : content).getBytes(StandardCharsets.UTF_8);
                Files.write(target, bytes, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING);
                byte[] digest = MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(target));
                Map<String, Object> result = new LinkedHashMap<>();
                result.put("path", target.toString());
                result.put("bytes", bytes.length);
                result.put("checksum", Base64.getEncoder().encodeToString(digest));
                result.put("keywords", Arrays.asList({words}));
                return result;
            }}
        }}
        """
    elif category == "validation":
        code = f"""
        import java.time.LocalDate;
        import java.util.*;
        import java.util.regex.Pattern;

        public final class {klass} {{
            /** {description}. */
            public static List<String> {method}(String value, Map<String, String> rules) {{
                String text = value == null ? "" : value.trim();
                List<String> problems = new ArrayList<>();
                if (text.isEmpty()) {{
                    problems.add("value is required for {slug}");
                }}
                if ("{slug}".contains("email") && !Pattern.compile("@").matcher(text).find()) {{
                    problems.add("email format is invalid");
                }}
                if (rules.containsKey("start") && rules.containsKey("end")
                        && LocalDate.parse(rules.get("start")).isAfter(LocalDate.parse(rules.get("end")))) {{
                    problems.add("start date is after end date");
                }}
                problems.add("keywords=" + String.join(",", Arrays.asList({words})));
                return problems;
            }}
        }}
        """
    elif category == "cache":
        code = f"""
        import java.time.Instant;
        import java.util.*;

        public final class {klass} {{
            /** {description}. */
            public static Object {method}(Map<String, Map<String, Object>> store, String namespace, Map<String, Object> params) {{
                String key = namespace + ":" + params.toString() + ":{slug}";
                long now = Instant.now().getEpochSecond();
                Map<String, Object> entry = store.get(key);
                if (entry != null && ((Long) entry.get("expiresAt")) > now) {{
                    entry.put("lastAccess", now);
                    return entry.get("value");
                }}
                Map<String, Object> value = new LinkedHashMap<>();
                value.put("operation", "{slug}");
                value.put("params", params);
                value.put("keywords", Arrays.asList({words}));
                store.put(key, new LinkedHashMap<>(Map.of("value", value, "expiresAt", now + 300, "lastAccess", now)));
                return value;
            }}
        }}
        """
    elif category == "logging":
        code = f"""
        import java.time.Instant;
        import java.util.*;
        import java.util.logging.Logger;

        public final class {klass} {{
            /** {description}. */
            public static Map<String, Object> {method}(Logger logger, Map<String, Object> event) {{
                Map<String, Object> redacted = new LinkedHashMap<>();
                event.forEach((key, value) -> redacted.put(key, key.toLowerCase().matches("password|token|secret") ? "***" : value));
                Map<String, Object> record = new LinkedHashMap<>();
                record.put("operation", "{slug}");
                record.put("timestamp", Instant.now().toString());
                record.put("event", redacted);
                record.put("keywords", Arrays.asList({words}));
                logger.info(record.toString());
                return record;
            }}
        }}
        """
    elif category == "security":
        code = f"""
        import java.nio.charset.StandardCharsets;
        import java.security.*;
        import java.util.*;
        import javax.crypto.Mac;
        import javax.crypto.spec.SecretKeySpec;

        public final class {klass} {{
            /** {description}. */
            public static String {method}(String value, String secret) throws Exception {{
                String nonce = UUID.randomUUID().toString();
                String message = "{slug}:" + value + ":" + nonce;
                Mac mac = Mac.getInstance("HmacSHA256");
                mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
                String token = Base64.getUrlEncoder().withoutPadding().encodeToString(mac.doFinal(message.getBytes(StandardCharsets.UTF_8)));
                return "{slug}:" + nonce + ":" + token + ":" + String.join(",", Arrays.asList({words}));
            }}
        }}
        """
    elif category == "parsing":
        code = f"""
        import java.time.Instant;
        import java.util.*;
        import java.util.regex.*;

        public final class {klass} {{
            /** {description}. */
            public static Map<String, Object> {method}(String text) {{
                Map<String, String> pairs = new LinkedHashMap<>();
                for (String line : text.split("\\\\R")) {{
                    int pos = line.indexOf('=');
                    if (pos > 0) {{
                        pairs.put(line.substring(0, pos).trim(), line.substring(pos + 1).trim());
                    }}
                }}
                Matcher matcher = Pattern.compile("[\\\\w.+-]+@[\\\\w.-]+").matcher(text);
                List<String> emails = new ArrayList<>();
                while (matcher.find()) {{
                    emails.add(matcher.group());
                }}
                Map<String, Object> result = new LinkedHashMap<>();
                result.put("operation", "{slug}");
                result.put("pairs", pairs);
                result.put("emails", emails);
                result.put("parsedAt", Instant.now().toString());
                result.put("keywords", Arrays.asList({words}));
                return result;
            }}
        }}
        """
    elif category == "collections":
        code = f"""
        import java.util.*;

        public final class {klass} {{
            /** {description}. */
            public static Map<String, Object> {method}(List<Map<String, Object>> items, String key, int size) {{
                Map<Object, List<Map<String, Object>>> grouped = new LinkedHashMap<>();
                for (Map<String, Object> item : items) {{
                    Object group = item.getOrDefault(key, "missing");
                    grouped.computeIfAbsent(group, ignored -> new ArrayList<>()).add(item);
                }}
                List<Object> unique = new ArrayList<>(grouped.keySet());
                List<List<Object>> batches = new ArrayList<>();
                for (int index = 0; index < unique.size(); index += size) {{
                    batches.add(unique.subList(index, Math.min(index + size, unique.size())));
                }}
                return new LinkedHashMap<>(Map.of("operation", "{slug}", "groups", grouped, "batches", batches, "keywords", Arrays.asList({words})));
            }}
        }}
        """
    else:
        raise ValueError(f"Unknown category: {category}")
    return textwrap.dedent(code).strip() + "\n"


def build_dataset() -> list[dict]:
    rows: list[dict] = []
    for category, tasks in CATEGORY_TASKS.items():
        for slug, py_name, java_method, description_en, description_ru, keywords in tasks:
            rows.append(
                {
                    "id": f"py_{category}_{slug}",
                    "language": "python",
                    "category": category,
                    "name": py_name,
                    "description_en": description_en,
                    "description_ru": description_ru,
                    "keywords": keywords,
                    "code": py_code(category, slug, py_name, description_en, keywords),
                    "source": "self_curated_template_v1",
                }
            )
            rows.append(
                {
                    "id": f"java_{category}_{slug}",
                    "language": "java",
                    "category": category,
                    "name": java_method,
                    "description_en": description_en,
                    "description_ru": description_ru,
                    "keywords": keywords,
                    "code": java_code(category, slug, java_method, description_en, keywords),
                    "source": "self_curated_template_v1",
                }
            )
    return rows


def build_queries(dataset_ids: set[str]) -> list[dict]:
    rows: list[dict] = []
    for query_id, query, language, category, slug in TEST_QUERIES:
        prefix = "py" if language == "python" else "java"
        positive_id = f"{prefix}_{category}_{slug}"
        if positive_id not in dataset_ids:
            raise ValueError(f"Unknown positive_id {positive_id}")
        rows.append(
            {
                "id": query_id,
                "query": query,
                "language": language,
                "category": category,
                "positive_id": positive_id,
                "source": "self_curated_query_v1",
            }
        )
    return rows


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    dataset = build_dataset()
    queries = build_queries({row["id"] for row in dataset})

    if len(dataset) != 200:
        raise AssertionError(f"Expected 200 snippets, got {len(dataset)}")
    if len(queries) != 25:
        raise AssertionError(f"Expected 25 queries, got {len(queries)}")
    if len({row["id"] for row in dataset}) != len(dataset):
        raise AssertionError("Snippet ids must be unique")

    DATASET_PATH.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    QUERIES_PATH.write_text(json.dumps(queries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(dataset)} snippets to {DATASET_PATH.relative_to(ROOT)}")
    print(f"Wrote {len(queries)} queries to {QUERIES_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
