from __future__ import annotations

from typing import Any

SUPPORTED_LOCALES = ("zh", "en", "ru", "es", "pt")

_MESSAGES = {
    "zh": {
        "invalid_secret": "密钥错误",
        "auth_required": "未登录或登录已过期",
        "masked_key": "Provider「{provider}」的 API Key 是脱敏占位符，禁止写回配置",
        "masked_key_invalid": "Provider「{provider}」的 API Key 已损坏（配置中仅存脱敏占位符），请重新输入真实 API Key 后再保存",
        "masked_key_missing": "Provider「{provider}」未填写真实 API Key（不能保存脱敏占位符）",
        "unknown_provider_type": "未知 Provider 类型：{kind}",
        "missing_id": "缺少 id",
        "duplicate_id": "id 已存在：{id}",
        "masked_key_input": "API Key 不能是脱敏占位符，请填写真实密钥",
        "provider_not_found": "Provider 不存在",
        "immutable_id": "不允许修改 id",
        "unsupported_test": "不支持测试",
        "test_exception": "测试异常：{error}",
        "invalid_kb_name": "知识库名称仅允许中文/字母/数字/下划线/连字符，长度 1-64",
        "embedding_not_found": "Embedding Provider 不存在：{provider}",
        "file_not_found": "文件不存在",
        "query_required": "query 不能为空",
        "task_not_found": "任务不存在",
        "no_acceptable_files": "没有可接受的文件",
        "upload_count_limit": "单次上传文件数 {count} 超过上限 {limit}",
        "upload_size_limit": "批量上传总大小超过上限 {limit} MB",
        "kb_reindex": "向量维度由 {old} 变为 {new}，请重建该知识库索引以应用新维度",
        "kb_provider_updated": "已更新，该知识库后续索引与检索将使用新 Provider",
        "model_required": "模型名不能为空",
        "merge_invalid": "kb_merge 仅支持 {values}",
        "inject_invalid": "inject_mode 仅支持 {values}",
        "kb_invalid": "kb 必须是字符串或字符串数组",
        "upstream_required": "必须指定 upstream",
        "model_exists": "模型名已存在：{name}",
        "mapping_not_found": "映射不存在",
        "immutable_model": "不允许修改模型名（请删除后重建）",
        "yaml_invalid": "YAML 解析失败：{error}",
        "config_mapping": "配置必须是 YAML 映射",
        "config_write_failed": "配置写入失败：{error}",
        "reload_failed": "配置热重载失败：{error}",
        "config_saved": "配置已保存并热重载",
        "config_reloaded": "配置已热重载",
        "test_success": "连接成功{details}",
        "test_failure": "连接失败：{error}",
        "api_key_not_found": "API Key 不存在",
        "api_key_created": "请立即复制此 API Key，之后将不再显示完整密钥",
    },
    "en": {
        "invalid_secret": "Invalid secret",
        "auth_required": "Not logged in or session expired",
        "masked_key": "Provider '{provider}' API key is a masked placeholder and cannot be written to configuration",
        "masked_key_invalid": "Provider '{provider}' API key is corrupted (only a masked placeholder is configured); enter a real API key before saving",
        "masked_key_missing": "Provider '{provider}' has no real API key (masked placeholders cannot be saved)",
        "unknown_provider_type": "Unknown provider type: {kind}", "missing_id": "Missing id", "duplicate_id": "id already exists: {id}",
        "masked_key_input": "API key cannot be a masked placeholder; enter a real key", "provider_not_found": "Provider not found", "immutable_id": "The id cannot be changed", "unsupported_test": "Testing is not supported", "test_exception": "Test failed: {error}",
        "invalid_kb_name": "Knowledge base name may contain only letters, numbers, underscores, hyphens, or Chinese characters, and must be 1-64 characters", "embedding_not_found": "Embedding provider not found: {provider}", "file_not_found": "File not found", "query_required": "query cannot be empty", "task_not_found": "Task not found", "no_acceptable_files": "No acceptable files", "upload_count_limit": "Number of uploaded files {count} exceeds the limit {limit}", "upload_size_limit": "Total batch upload size exceeds {limit} MB", "kb_reindex": "Vector dimension changed from {old} to {new}; rebuild this knowledge base index to apply the new dimension", "kb_provider_updated": "Updated; subsequent indexing and retrieval will use the new provider", "model_required": "Model name cannot be empty", "merge_invalid": "kb_merge supports only {values}", "inject_invalid": "inject_mode supports only {values}", "kb_invalid": "kb must be a string or an array of strings", "upstream_required": "upstream is required", "model_exists": "Model name already exists: {name}", "mapping_not_found": "Mapping not found", "immutable_model": "Model name cannot be changed (delete and recreate it)", "yaml_invalid": "YAML parse failed: {error}", "config_mapping": "Configuration must be a YAML mapping", "config_write_failed": "Configuration write failed: {error}", "reload_failed": "Configuration hot reload failed: {error}", "config_saved": "Configuration saved and reloaded", "config_reloaded": "Configuration reloaded", "test_success": "Connection successful{details}", "test_failure": "Connection failed: {error}", "api_key_not_found": "API key not found", "api_key_created": "Copy this API key now. It will not be shown again.",
    },
}

_MESSAGES["ru"] = {
    "invalid_secret": "Неверный секрет",
    "auth_required": "Вход не выполнен или срок действия сеанса истёк",
    "masked_key": "API-ключ провайдера «{provider}» является замаскированной заглушкой и не может быть записан в конфигурацию",
    "masked_key_invalid": "API-ключ провайдера «{provider}» повреждён (в конфигурации указана только замаскированная заглушка); введите настоящий API-ключ перед сохранением",
    "masked_key_missing": "Для провайдера «{provider}» не указан настоящий API-ключ (замаскированные заглушки сохранять нельзя)",
    "unknown_provider_type": "Неизвестный тип провайдера: {kind}",
    "missing_id": "Отсутствует id",
    "duplicate_id": "id уже существует: {id}",
    "masked_key_input": "API-ключ не может быть замаскированной заглушкой; введите настоящий ключ",
    "provider_not_found": "Провайдер не найден",
    "immutable_id": "Изменение id не разрешено",
    "unsupported_test": "Тестирование не поддерживается",
    "test_exception": "Ошибка тестирования: {error}",
    "invalid_kb_name": "Имя базы знаний может содержать только буквы, цифры, символы подчёркивания, дефисы и китайские иероглифы; длина от 1 до 64 символов",
    "embedding_not_found": "Embedding-провайдер не найден: {provider}",
    "file_not_found": "Файл не найден",
    "query_required": "query не может быть пустым",
    "task_not_found": "Задача не найдена",
    "no_acceptable_files": "Нет подходящих файлов",
    "upload_count_limit": "Количество загруженных файлов {count} превышает лимит {limit}",
    "upload_size_limit": "Общий размер пакетной загрузки превышает {limit} МБ",
    "kb_reindex": "Размерность вектора изменилась с {old} на {new}; перестройте индекс этой базы знаний, чтобы применить новую размерность",
    "kb_provider_updated": "Обновлено; последующие индексация и поиск будут использовать нового провайдера",
    "model_required": "Имя модели не может быть пустым",
    "merge_invalid": "kb_merge поддерживает только {values}",
    "inject_invalid": "inject_mode поддерживает только {values}",
    "kb_invalid": "kb должен быть строкой или массивом строк",
    "upstream_required": "Необходимо указать upstream",
    "model_exists": "Имя модели уже существует: {name}",
    "mapping_not_found": "Сопоставление не найдено",
    "immutable_model": "Имя модели нельзя изменить (удалите модель и создайте её заново)",
    "yaml_invalid": "Ошибка разбора YAML: {error}",
    "config_mapping": "Конфигурация должна быть YAML-сопоставлением",
    "config_write_failed": "Не удалось записать конфигурацию: {error}",
    "reload_failed": "Не удалось перезагрузить конфигурацию: {error}",
    "config_saved": "Конфигурация сохранена и перезагружена",
    "config_reloaded": "Конфигурация перезагружена",
    "test_success": "Подключение успешно{details}",
    "test_failure": "Ошибка подключения: {error}",
    "api_key_not_found": "API-ключ не найден",
    "api_key_created": "Скопируйте этот API-ключ сейчас. Позже полный ключ больше не будет показан.",
}
_MESSAGES["es"] = {
    "invalid_secret": "Secreto no válido",
    "auth_required": "No ha iniciado sesión o la sesión ha caducado",
    "masked_key": "La clave API del proveedor «{provider}» es un marcador enmascarado y no se puede escribir en la configuración",
    "masked_key_invalid": "La clave API del proveedor «{provider}» está dañada (solo hay un marcador enmascarado en la configuración); introduzca una clave API real antes de guardar",
    "masked_key_missing": "El proveedor «{provider}» no tiene una clave API real (no se pueden guardar marcadores enmascarados)",
    "unknown_provider_type": "Tipo de proveedor desconocido: {kind}",
    "missing_id": "Falta id",
    "duplicate_id": "El id ya existe: {id}",
    "masked_key_input": "La clave API no puede ser un marcador enmascarado; introduzca una clave real",
    "provider_not_found": "Proveedor no encontrado",
    "immutable_id": "No se puede cambiar el id",
    "unsupported_test": "Las pruebas no son compatibles",
    "test_exception": "Prueba fallida: {error}",
    "invalid_kb_name": "El nombre de la base de conocimiento solo puede contener letras, números, guiones bajos, guiones o caracteres chinos, y debe tener entre 1 y 64 caracteres",
    "embedding_not_found": "Proveedor de embeddings no encontrado: {provider}",
    "file_not_found": "Archivo no encontrado",
    "query_required": "query no puede estar vacío",
    "task_not_found": "Tarea no encontrada",
    "no_acceptable_files": "No hay archivos aceptables",
    "upload_count_limit": "El número de archivos subidos {count} supera el límite {limit}",
    "upload_size_limit": "El tamaño total de la carga por lotes supera {limit} MB",
    "kb_reindex": "La dimensión del vector cambió de {old} a {new}; reconstruya el índice de esta base de conocimiento para aplicar la nueva dimensión",
    "kb_provider_updated": "Actualizado; las próximas operaciones de indexación y búsqueda usarán el nuevo proveedor",
    "model_required": "El nombre del modelo no puede estar vacío",
    "merge_invalid": "kb_merge solo admite {values}",
    "inject_invalid": "inject_mode solo admite {values}",
    "kb_invalid": "kb debe ser una cadena o un array de cadenas",
    "upstream_required": "upstream es obligatorio",
    "model_exists": "El nombre del modelo ya existe: {name}",
    "mapping_not_found": "Asignación no encontrada",
    "immutable_model": "No se puede cambiar el nombre del modelo (elimínelo y créelo de nuevo)",
    "yaml_invalid": "Error al analizar YAML: {error}",
    "config_mapping": "La configuración debe ser una asignación YAML",
    "config_write_failed": "Error al escribir la configuración: {error}",
    "reload_failed": "Error al recargar la configuración: {error}",
    "config_saved": "Configuración guardada y recargada",
    "config_reloaded": "Configuración recargada",
    "test_success": "Conexión correcta{details}",
    "test_failure": "Error de conexión: {error}",
    "api_key_not_found": "Clave API no encontrada",
    "api_key_created": "Copie esta clave API ahora. Después no se volverá a mostrar completa.",
}
_MESSAGES["pt"] = {
    "invalid_secret": "Segredo inválido",
    "auth_required": "Não iniciou sessão ou a sessão expirou",
    "masked_key": "A chave API do provider «{provider}» é um marcador mascarado e não pode ser gravada na configuração",
    "masked_key_invalid": "A chave API do provider «{provider}» está corrompida (apenas um marcador mascarado está configurado); introduza uma chave API real antes de guardar",
    "masked_key_missing": "O provider «{provider}» não tem uma chave API real (não é possível guardar marcadores mascarados)",
    "unknown_provider_type": "Tipo de provider desconhecido: {kind}",
    "missing_id": "Falta o id",
    "duplicate_id": "O id já existe: {id}",
    "masked_key_input": "A chave API não pode ser um marcador mascarado; introduza uma chave real",
    "provider_not_found": "Provider não encontrado",
    "immutable_id": "Não é permitido alterar o id",
    "unsupported_test": "O teste não é suportado",
    "test_exception": "Falha no teste: {error}",
    "invalid_kb_name": "O nome da base de conhecimento pode conter apenas letras, números, sublinhados, hífenes ou caracteres chineses, e deve ter entre 1 e 64 caracteres",
    "embedding_not_found": "Embedding provider não encontrado: {provider}",
    "file_not_found": "Ficheiro não encontrado",
    "query_required": "query não pode estar vazio",
    "task_not_found": "Tarefa não encontrada",
    "no_acceptable_files": "Não existem ficheiros aceitáveis",
    "upload_count_limit": "O número de ficheiros carregados {count} excede o limite {limit}",
    "upload_size_limit": "O tamanho total do carregamento em lote excede {limit} MB",
    "kb_reindex": "A dimensão do vetor mudou de {old} para {new}; reconstrua o índice desta base de conhecimento para aplicar a nova dimensão",
    "kb_provider_updated": "Atualizado; as próximas operações de indexação e pesquisa usarão o novo provider",
    "model_required": "O nome do modelo não pode estar vazio",
    "merge_invalid": "kb_merge suporta apenas {values}",
    "inject_invalid": "inject_mode suporta apenas {values}",
    "kb_invalid": "kb deve ser uma string ou um array de strings",
    "upstream_required": "upstream é obrigatório",
    "model_exists": "O nome do modelo já existe: {name}",
    "mapping_not_found": "Mapeamento não encontrado",
    "immutable_model": "Não é possível alterar o nome do modelo (elimine-o e crie-o novamente)",
    "yaml_invalid": "Falha ao analisar YAML: {error}",
    "config_mapping": "A configuração deve ser um mapeamento YAML",
    "config_write_failed": "Falha ao escrever a configuração: {error}",
    "reload_failed": "Falha ao recarregar a configuração: {error}",
    "config_saved": "Configuração guardada e recarregada",
    "config_reloaded": "Configuração recarregada",
    "test_success": "Ligação bem-sucedida{details}",
    "test_failure": "Falha na ligação: {error}",
    "api_key_not_found": "Chave API não encontrada",
    "api_key_created": "Copie esta chave API agora. Ela não será mostrada novamente por completo.",
}


_DISCOVERY_MESSAGES = {
    "zh": ("此 Provider 不支持获取模型列表", "请输入有效的 HTTP(S) 上游地址", "地址或接口类型已改变，请重新输入 API Key 后获取模型", "上游获取模型失败（HTTP {status}）", "获取模型失败：连接异常或上游响应格式无效"),
    "en": ("Model discovery is not supported for this provider", "Enter a valid HTTP(S) upstream URL", "The URL or protocol changed; re-enter the API key to fetch models", "Upstream model discovery failed (HTTP {status})", "Model discovery failed: connection error or invalid upstream response"),
    "ru": ("Получение моделей не поддерживается для этого провайдера", "Введите корректный HTTP(S) URL сервера", "URL или протокол изменён; введите API-ключ заново", "Ошибка получения моделей (HTTP {status})", "Ошибка получения моделей: нет соединения или неверный ответ сервера"),
    "es": ("Este proveedor no admite el listado de modelos", "Introduce una URL HTTP(S) válida del servidor", "La URL o el protocolo ha cambiado; vuelve a introducir la clave API", "Error al obtener modelos del servidor (HTTP {status})", "Error al obtener modelos: conexión fallida o respuesta no válida"),
    "pt": ("Este provedor não suporta a descoberta de modelos", "Digite uma URL HTTP(S) válida do servidor", "A URL ou o protocolo mudou; digite a chave de API novamente", "Falha ao obter modelos do servidor (HTTP {status})", "Falha ao obter modelos: erro de conexão ou resposta inválida"),
}
for _locale, _values in _DISCOVERY_MESSAGES.items():
    _MESSAGES[_locale].update(zip(("discovery_unsupported", "discovery_url", "discovery_key_changed", "discovery_status", "discovery_failed"), _values))


_KB_MESSAGES = {
    "zh": ("知识库已存在", "知识库不存在"),
    "en": ("Knowledge base already exists", "Knowledge base not found"),
    "ru": ("База знаний уже существует", "База знаний не найдена"),
    "es": ("La base de conocimiento ya existe", "Base de conocimiento no encontrada"),
    "pt": ("A base de conhecimento já existe", "Base de conhecimento não encontrada"),
}
for _locale, _values in _KB_MESSAGES.items():
    _MESSAGES[_locale].update(zip(("kb_exists", "kb_not_found"), _values))


_SETTINGS_MESSAGES = {
    "zh": ("设置项不能为空", "扩展名必须以点开头，且不能包含路径分隔符或空格", "指定的 Provider 不存在：{field}"),
    "en": ("Settings cannot be null", "Extensions must start with a dot and contain no path separators or spaces", "Unknown provider for {field}"),
    "ru": ("Настройки не могут быть пустыми", "Расширения должны начинаться с точки и не содержать разделителей пути или пробелов", "Неизвестный провайдер для {field}"),
    "es": ("Los ajustes no pueden ser nulos", "Las extensiones deben empezar por un punto y no contener separadores de ruta ni espacios", "Proveedor desconocido para {field}"),
    "pt": ("As configurações não podem ser nulas", "As extensões devem começar com um ponto e não conter separadores de caminho nem espaços", "Provedor desconhecido para {field}"),
}
for _locale, _values in _SETTINGS_MESSAGES.items():
    _MESSAGES[_locale].update(zip(("settings_null", "extensions_invalid", "settings_provider_unknown"), _values))


def translate(key: str, locale: str = "zh", **params: Any) -> str:
    locale = locale.split("-", 1)[0].lower()
    template = _MESSAGES.get(locale, _MESSAGES["zh"]).get(key) or _MESSAGES["zh"].get(key) or key
    return template.format(**params)


def locale_from_request(request: Any) -> str:
    header = request.headers.get("accept-language", "")
    for item in header.split(","):
        language = item.split(";", 1)[0].strip().lower()
        base = language.split("-", 1)[0]
        if base in SUPPORTED_LOCALES:
            return base
    return "zh"
