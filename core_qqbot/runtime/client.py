"""QQ 官方机器人异步运行时客户端与素材缓存台账。

统一收口：
- 从 `qqbot_config` 读取机器人 AppID / AppSecret / API 地址
- 缓存与并发合并 `access_token`（提前 60 秒刷新）
- 以异步 `httpx` 实现 `core.media.Transport`
- 维护本地内容哈希缓存台账（`media_cache.json`），多插件共用时避免重复烧配额
- 串行化上传并按最久未使用淘汰超额素材
"""

from __future__ import annotations

import os
import json
import time
import asyncio
import hashlib
import tempfile
from typing import TypedDict
from pathlib import Path

import httpx

from gsuid_core.pool import to_thread
from gsuid_core.logger import logger

from ..core.media import (
    IMAGE_TTL_SECONDS,
    MAX_IMAGES_PER_BOT,
    MediaError,
    MediaImage,
    delete_image,
    upload_image,
)
from ..qqbot_config import (
    KEY_APP_ID,
    KEY_API_BASE,
    KEY_APP_SECRET,
    DEFAULT_API_BASE,
    KEY_MEDIA_ENABLED,
    KEY_MEDIA_MAX_QUOTA,
    qqbot_config,
)
from ..utils.resource.RESOURCE_PATH import MEDIA_CACHE_PATH

HTTP_TIMEOUT_SECONDS = 20.0
UPLOAD_TIMEOUT_SECONDS = 60.0
TOKEN_REFRESH_MARGIN_SECONDS = 60.0
ERROR_IMAGE_GONE = 40035008
ERROR_QUOTA_EXCEEDED = 40035007


class MediaCacheEntry(TypedDict):
    """本地素材台账单条记录。"""

    image_id: str
    url: str
    preview_url: str
    expires_at: float
    last_used_at: float


_token_cache: dict[tuple[str, str], tuple[str, float]] = {}
_token_lock = asyncio.Lock()
_upload_lock = asyncio.Lock()


def _read_str(key: str) -> str:
    value = qqbot_config.get_config(key).data
    return value.strip() if isinstance(value, str) else ""


def _read_bool(key: str) -> bool:
    value = qqbot_config.get_config(key).data
    return value if isinstance(value, bool) else False


def _read_int(key: str, fallback: int) -> int:
    value = qqbot_config.get_config(key).data
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    return fallback


def get_app_id() -> str:
    """获取当前配置的 QQ 官方机器人 AppID。"""
    return _read_str(KEY_APP_ID)


def get_app_secret() -> str:
    """获取当前配置的 QQ 官方机器人 AppSecret。"""
    return _read_str(KEY_APP_SECRET)


def get_api_base() -> str:
    """获取当前配置的 QQ 开放平台 API 地址。"""
    base = _read_str(KEY_API_BASE).rstrip("/")
    return base or DEFAULT_API_BASE


def get_media_max_quota() -> int:
    """获取有效的素材库配额上限（夹在 1..100 之间）。"""
    configured = _read_int(KEY_MEDIA_MAX_QUOTA, MAX_IMAGES_PER_BOT)
    return max(1, min(MAX_IMAGES_PER_BOT, configured))


def is_media_enabled() -> bool:
    """返回配置中是否启用了官方素材图库上传。"""
    return _read_bool(KEY_MEDIA_ENABLED)


def is_media_configured() -> bool:
    """返回是否已填写完整的 AppID 与 AppSecret。"""
    return bool(get_app_id() and get_app_secret())


def is_media_ready() -> bool:
    """返回素材图库是否已启用且凭证齐全。"""
    return is_media_enabled() and is_media_configured()


def _parse_int_value(raw: object, fallback: int) -> int:
    if isinstance(raw, int) and not isinstance(raw, bool):
        return raw
    if isinstance(raw, str) and raw.isdigit():
        return int(raw)
    return fallback


def _parse_json_object(response: httpx.Response) -> dict[str, object]:
    if not response.content:
        return {}
    decoded = response.json()
    if not isinstance(decoded, dict):
        raise MediaError(-1, "QQ 开放平台返回了非对象响应")
    result: dict[str, object] = {}
    for k, v in decoded.items():
        if isinstance(k, str):
            result[k] = v
    return result


def _auth_headers(token: str) -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"QQBot {token}"
    return headers


class HttpxMediaTransport:
    """基于异步 httpx 的 `core.media.Transport` 实现。"""

    def __init__(self, base_url: str, token: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._token = token

    async def post_json(self, path: str, body: dict[str, object]) -> tuple[int, dict[str, object]]:
        url = f"{self._base_url}{path}"
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT_SECONDS) as client:
            response = await client.post(url, json=body, headers=_auth_headers(self._token))
        return response.status_code, _parse_json_object(response)

    async def put_bytes(self, url: str, data: bytes, content_type: str) -> tuple[int, dict[str, str]]:
        async with httpx.AsyncClient(timeout=UPLOAD_TIMEOUT_SECONDS) as client:
            response = await client.put(url, content=data, headers={"Content-Type": content_type})
        headers: dict[str, str] = {}
        for k, v in response.headers.items():
            headers[k] = v
        return response.status_code, headers

    async def delete(self, path: str) -> tuple[int, dict[str, object]]:
        url = f"{self._base_url}{path}"
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT_SECONDS) as client:
            response = await client.delete(url, headers=_auth_headers(self._token))
        return response.status_code, _parse_json_object(response)


async def get_access_token() -> str:
    """获取 QQ 官方机器人 access_token（带缓存与并发合并）。"""
    app_id = get_app_id()
    app_secret = get_app_secret()
    if not app_id or not app_secret:
        raise MediaError(-1, "未在 core_qqbot 配置中填写 AppID 或 AppSecret")
    base_url = get_api_base()
    cache_key = (base_url, app_id)
    now = time.time()
    cached = _token_cache[cache_key] if cache_key in _token_cache else None
    if cached is not None and cached[1] - TOKEN_REFRESH_MARGIN_SECONDS > now:
        return cached[0]

    async with _token_lock:
        now = time.time()
        cached = _token_cache[cache_key] if cache_key in _token_cache else None
        if cached is not None and cached[1] - TOKEN_REFRESH_MARGIN_SECONDS > now:
            return cached[0]
        url = f"{base_url}/app/getAppAccessToken"
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT_SECONDS) as client:
            response = await client.post(
                url,
                json={"appId": app_id, "clientSecret": app_secret},
                headers=_auth_headers(""),
            )
        payload = _parse_json_object(response)
        if not 200 <= response.status_code < 300:
            code = _parse_int_value(payload["code"] if "code" in payload else None, response.status_code)
            raw_msg = payload["message"] if "message" in payload else f"HTTP {response.status_code}"
            raise MediaError(code, str(raw_msg))
        raw_token = payload["access_token"] if "access_token" in payload else ""
        token = raw_token if isinstance(raw_token, str) else ""
        if not token:
            raise MediaError(-1, "未从 QQ 开放平台取得 access_token")
        ttl = _parse_int_value(payload["expires_in"] if "expires_in" in payload else None, 7200)
        _token_cache[cache_key] = (token, time.time() + ttl)
        return token


def _is_cache_entry(value: object) -> bool:
    if not isinstance(value, dict):
        return False
    return (
        "image_id" in value
        and isinstance(value["image_id"], str)
        and "url" in value
        and isinstance(value["url"], str)
        and "preview_url" in value
        and isinstance(value["preview_url"], str)
        and "expires_at" in value
        and isinstance(value["expires_at"], (int, float))
        and "last_used_at" in value
        and isinstance(value["last_used_at"], (int, float))
    )


@to_thread
def _load_media_cache(path: Path) -> dict[str, MediaCacheEntry]:
    if not path.is_file():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return {}
    entries: dict[str, MediaCacheEntry] = {}
    for key, val in raw.items():
        if isinstance(key, str) and _is_cache_entry(val):
            entries[key] = MediaCacheEntry(
                image_id=val["image_id"],
                url=val["url"],
                preview_url=val["preview_url"],
                expires_at=float(val["expires_at"]),
                last_used_at=float(val["last_used_at"]),
            )
    return entries


@to_thread
def _save_media_cache(path: Path, entries: dict[str, MediaCacheEntry]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(entries, ensure_ascii=False, indent=2)
    fd, tmp_name = tempfile.mkstemp(prefix=".media_cache_", suffix=".tmp", dir=path.parent)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(content)
    os.replace(tmp_name, path)


def _media_cache_key(app_id: str, data: bytes) -> str:
    digest = hashlib.sha256(data).hexdigest()
    return f"{app_id}:{digest}"


async def _evict_if_needed(
    app_id: str,
    entries: dict[str, MediaCacheEntry],
    transport: HttpxMediaTransport,
    reserve_slots: int,
) -> bool:
    """按最久未使用顺序删除超出配额的缓存素材，返回是否有变动。"""
    prefix = f"{app_id}:"
    app_keys = [k for k in entries if k.startswith(prefix)]
    limit = max(0, get_media_max_quota() - reserve_slots)
    if len(app_keys) <= limit:
        return False
    app_keys.sort(key=lambda k: entries[k]["last_used_at"])
    evict_count = len(app_keys) - limit
    for key in app_keys[:evict_count]:
        entry = entries[key]
        if entry["image_id"]:
            try:
                await delete_image(image_id=entry["image_id"], transport=transport)
            except MediaError as exc:
                if exc.code != ERROR_IMAGE_GONE:
                    logger.warning(f"[core_qqbot] 淘汰素材 {entry['image_id']} 失败: {exc}")
                    continue
        del entries[key]
    return True


async def ensure_media_image(data: bytes, file_name: str) -> MediaImage:
    """上传本地图片到 QQ 官方素材库（同内容自动复用，超额自动按 LRU 淘汰）。

    凭证与开关统一读取 `core_qqbot` 的 WebConsole 配置。
    """
    if not is_media_enabled():
        raise MediaError(-1, "core_qqbot 未启用官方素材图库上传")
    app_id = get_app_id()
    if not app_id or not get_app_secret():
        raise MediaError(-1, "未在 core_qqbot 配置中填写 AppID 或 AppSecret")

    cache_key = _media_cache_key(app_id, data)
    now = time.time()
    async with _upload_lock:
        entries = await _load_media_cache(MEDIA_CACHE_PATH)
        if cache_key in entries:
            cached = entries[cache_key]
            if cached["expires_at"] > now:
                cached["last_used_at"] = now
                await _save_media_cache(MEDIA_CACHE_PATH, entries)
                return MediaImage(
                    image_id=cached["image_id"],
                    url=cached["url"],
                    ttl=int(cached["expires_at"] - now),
                    preview_url=cached["preview_url"],
                )
            del entries[cache_key]

        token = await get_access_token()
        transport = HttpxMediaTransport(get_api_base(), token)
        await _evict_if_needed(app_id, entries, transport, reserve_slots=1)

        try:
            uploaded = await upload_image(data=data, file_name=file_name, transport=transport)
        except MediaError as exc:
            if exc.code != ERROR_QUOTA_EXCEEDED:
                raise
            evicted = await _evict_if_needed(app_id, entries, transport, reserve_slots=2)
            if not evicted:
                raise
            uploaded = await upload_image(data=data, file_name=file_name, transport=transport)

        ttl = uploaded.ttl if uploaded.ttl > 0 else IMAGE_TTL_SECONDS
        entries[cache_key] = MediaCacheEntry(
            image_id=uploaded.image_id,
            url=uploaded.url,
            preview_url=uploaded.preview_url,
            expires_at=time.time() + ttl,
            last_used_at=time.time(),
        )
        await _save_media_cache(MEDIA_CACHE_PATH, entries)
        return uploaded


async def remove_media_image(image_id: str) -> bool:
    """从平台删除指定素材并同步清理本地台账记录。"""
    token = await get_access_token()
    transport = HttpxMediaTransport(get_api_base(), token)
    await delete_image(image_id=image_id, transport=transport)
    async with _upload_lock:
        entries = await _load_media_cache(MEDIA_CACHE_PATH)
        stale_keys = [k for k, v in entries.items() if v["image_id"] == image_id]
        for key in stale_keys:
            del entries[key]
        if stale_keys:
            await _save_media_cache(MEDIA_CACHE_PATH, entries)
    return True


def clear_token_cache() -> None:
    """清空进程内 access_token 缓存（例如修改配置后强制刷新）。"""
    _token_cache.clear()
