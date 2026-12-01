"""管理 API：设置（查看 / 编辑配置 YAML，热重载）。"""
from __future__ import annotations

import copy

import yaml
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StrictStr
from typing import Literal

from .admin_common import get_state, require_admin
from ..config import is_masked
from ..i18n import locale_from_request, translate

router = APIRouter()


@router.get("/admin/settings")
async def get_settings(request: Request):
    require_admin(request)
    state = get_state(request)
    return {"config": state.config.sanitized()}


@router.get("/admin/settings/raw")
async def get_settings_raw(request: Request):
    require_admin(request)
    state = get_state(request)
    # 必须深拷贝：直接返回 raw() 引用并原地脱敏会污染服务内存配置，
    # 导致后续保存把 "****" 写回磁盘（API Key 全部失效的根因）
    raw = copy.deepcopy(state.config.raw())
    raw.pop("_mtime", None)
    # api_key 脱敏
    for section in ("upstreams", "embeddings", "rerankers"):
        for item in raw.get(section, []) or []:
            if isinstance(item, dict) and item.get("api_key"):
                item["api_key"] = "****"
    text = yaml.safe_dump(raw, allow_unicode=True, sort_keys=False, default_flow_style=False)
    return {"content": text}


def _restore_secrets(request: Request, state, old: dict, new: dict) -> None:
    """api_key 为脱敏占位（**** / sk-****xxx）或缺失时，保留旧密钥；旧密钥已损坏时强制要求新值。"""
    for section in ("upstreams", "embeddings", "rerankers"):
        old_items = {i.get("id"): i for i in (old.get(section) or [])}
        for item in new.get(section) or []:
            if not isinstance(item, dict):
                continue
            new_key = item.get("api_key")
            old_item = old_items.get(item.get("id"))
            old_key = (old_item or {}).get("api_key") if old_item else None
            if is_masked(old_key):
                # 旧密钥已损坏（历史写入过脱敏占位）：不允许继续写脱敏/空值
                if is_masked(new_key) or not new_key:
                    raise HTTPException(
                        status_code=400,
                        detail=translate("masked_key_invalid", locale_from_request(request), provider=item.get("id")),
                    )
                continue  # new_key 为真实值，直接使用
            if is_masked(new_key) or new_key in (None, ""):
                if old_key:
                    item["api_key"] = old_key
                elif is_masked(new_key):
                    # 无旧值可恢复且提交的是脱敏占位：拒绝入库
                    raise HTTPException(
                        status_code=400,
                        detail=translate("masked_key_missing", locale_from_request(request), provider=item.get("id")),
                    )


class GuiSection(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RagSettings(GuiSection):
    inject_template: StrictStr | None = None
    max_context_tokens: StrictInt | None = Field(default=None, ge=1)
    top_k: StrictInt | None = Field(default=None, ge=1)
    score_threshold: float | None = Field(default=None, ge=0, le=1, allow_inf_nan=False)
    rerank_top_k: StrictInt | None = Field(default=None, ge=1)
    query_source: Literal["last_user", "last_message", "all_user"] | None = None
    embed_provider: StrictStr | None = None
    rerank_provider: StrictStr | None = None


class UploadSettings(GuiSection):
    max_file_size_mb: StrictInt | None = Field(default=None, ge=1)
    max_files_per_batch: StrictInt | None = Field(default=None, ge=1)
    max_batch_size_mb: StrictInt | None = Field(default=None, ge=1)
    max_extract_size_mb: StrictInt | None = Field(default=None, ge=1)
    max_embed_concurrency: StrictInt | None = Field(default=None, ge=1)
    max_upload_concurrency: StrictInt | None = Field(default=None, ge=1)
    allowed_extensions: list[StrictStr] | None = None
    archive_extensions: list[StrictStr] | None = None


class SecuritySettings(GuiSection):
    session_ttl_hours: StrictInt | None = Field(default=None, ge=1)
    log_query: StrictBool | None = None
    log_response: StrictBool | None = None


class LoggingSettings(GuiSection):
    request_log_db: StrictStr | None = Field(default=None, min_length=1)
    keep_days: StrictInt | None = Field(default=None, ge=1)


class GuiConfig(GuiSection):
    rag: RagSettings | None = None
    upload: UploadSettings | None = None
    security: SecuritySettings | None = None
    logging: LoggingSettings | None = None


class GuiSettingsBody(GuiSection):
    config: GuiConfig


@router.get("/admin/settings/gui")
async def get_gui_settings(request: Request):
    require_admin(request)
    cfg = get_state(request).config.raw()
    # Only expose supported fields, never provider credentials or arbitrary raw fields.
    sections = {"rag": RagSettings, "upload": UploadSettings,
                "security": SecuritySettings, "logging": LoggingSettings}
    return {"config": {
        section: {key: copy.deepcopy(value) for key, value in (cfg.get(section) or {}).items()
                  if key in model.model_fields}
        for section, model in sections.items()
    }}


@router.put("/admin/settings/gui")
async def update_gui_settings(request: Request, body: GuiSettingsBody):
    require_admin(request)
    state = get_state(request)
    patch = body.config.model_dump(exclude_unset=True)
    for section, values in patch.items():
        if values is None or any(v is None for v in values.values()):
            raise HTTPException(status_code=400, detail=translate("settings_null", locale_from_request(request)))
        for key in ("allowed_extensions", "archive_extensions"):
            if key in values and any(not ext.startswith(".") or len(ext) < 2
                                     or any(c in ext for c in "/\\ ") for ext in values[key]):
                raise HTTPException(status_code=400, detail=translate("extensions_invalid", locale_from_request(request)))
    cfg = copy.deepcopy(state.config.raw())
    for section, values in patch.items():
        cfg.setdefault(section, {}).update(values)
    rag = cfg.get("rag") or {}
    for key, providers in (("embed_provider", "embeddings"), ("rerank_provider", "rerankers")):
        if key in patch.get("rag", {}) and rag.get(key) and not any(
            p.get("id") == rag[key] for p in cfg.get(providers, []) if isinstance(p, dict)
        ):
            raise HTTPException(status_code=400, detail=translate("settings_provider_unknown", locale_from_request(request), field=key))
    # Serialize only the patch: ConfigManager preserves unrelated/unknown config and secrets.
    try:
        state.config.update_yaml(yaml.safe_dump(patch, allow_unicode=True, sort_keys=False))
    except Exception as e:
        raise HTTPException(status_code=400, detail=translate("config_write_failed", locale_from_request(request), error=e))
    try:
        state.reload()
    except Exception as e:
        raise HTTPException(status_code=500, detail=translate("reload_failed", locale_from_request(request), error=e))
    return {"ok": True, "message": translate("config_saved", locale_from_request(request))}


class SettingsBody(BaseModel):
    content: str


@router.put("/admin/settings")
async def update_settings(request: Request, body: SettingsBody):
    require_admin(request)
    state = get_state(request)
    try:
        parsed = yaml.safe_load(body.content)
    except yaml.YAMLError as e:
        raise HTTPException(status_code=400, detail=translate("yaml_invalid", locale_from_request(request), error=e))
    if not isinstance(parsed, dict):
        raise HTTPException(status_code=400, detail=translate("config_mapping", locale_from_request(request)))
    _restore_secrets(request, state, state.config.raw(), parsed)
    try:
        state.config.update_yaml(yaml.safe_dump(parsed, allow_unicode=True, sort_keys=False, default_flow_style=False))
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=translate("config_write_failed", locale_from_request(request), error=e))
    try:
        state.reload()
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=translate("reload_failed", locale_from_request(request), error=e))
    return {"ok": True, "message": translate("config_saved", locale_from_request(request))}
