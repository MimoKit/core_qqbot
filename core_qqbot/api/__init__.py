"""core_qqbot 对外公开 API 门面。

业务插件推荐这样引用：

    # 硬依赖（必须安装 core_qqbot）
    from core_qqbot.api import md, command, make_keyboard, ensure_media_image, send_markdown

    # 软依赖（未安装 core_qqbot 时自动降级）
    from gsuid_core.meta_plugins import import_api

    if import_api("core_qqbot") is not None:
        from core_qqbot.api import md, ensure_media_image, send_markdown
"""

from ..core import md, media, message, keyboard
from ..version import core_qqbot_version
from ..core.media import (
    MAX_IMAGE_BYTES,
    IMAGE_TTL_SECONDS,
    MAX_IMAGES_PER_BOT,
    Transport,
    MediaError,
    MediaImage,
    delete_image,
    upload_image,
)
from ..core.message import Message, markdown_payload, markdown_with_keyboard
from ..qqbot_config import (
    KEY_APP_ID,
    KEY_API_BASE,
    KEY_APP_SECRET,
    KEY_MEDIA_ENABLED,
    KEY_MEDIA_MAX_QUOTA,
    qqbot_config,
)
from ..core.keyboard import (
    MAX_ROWS,
    STYLE_BLUE,
    STYLE_GREY,
    Button,
    Keyboard,
    link,
    command,
    callback,
    for_roles,
    for_users,
    for_admins,
    make_keyboard,
)
from ..runtime.client import (
    MediaCacheEntry,
    HttpxMediaTransport,
    get_app_id,
    get_api_base,
    get_app_secret,
    is_media_ready,
    get_access_token,
    is_media_enabled,
    clear_token_cache,
    ensure_media_image,
    remove_media_image,
    get_media_max_quota,
    is_media_configured,
)
from ..runtime.sender import send_markdown, to_gscore_buttons, is_official_qq_bot

__version__ = core_qqbot_version

__all__ = [
    "IMAGE_TTL_SECONDS",
    "KEY_API_BASE",
    "KEY_APP_ID",
    "KEY_APP_SECRET",
    "KEY_MEDIA_ENABLED",
    "KEY_MEDIA_MAX_QUOTA",
    "MAX_IMAGES_PER_BOT",
    "MAX_IMAGE_BYTES",
    "MAX_ROWS",
    "STYLE_BLUE",
    "STYLE_GREY",
    "Button",
    "HttpxMediaTransport",
    "Keyboard",
    "MediaCacheEntry",
    "MediaError",
    "MediaImage",
    "Message",
    "Transport",
    "__version__",
    "callback",
    "clear_token_cache",
    "command",
    "delete_image",
    "ensure_media_image",
    "for_admins",
    "for_roles",
    "for_users",
    "get_access_token",
    "get_api_base",
    "get_app_id",
    "get_app_secret",
    "get_media_max_quota",
    "is_media_configured",
    "is_media_enabled",
    "is_media_ready",
    "is_official_qq_bot",
    "keyboard",
    "link",
    "make_keyboard",
    "markdown_payload",
    "markdown_with_keyboard",
    "md",
    "media",
    "message",
    "qqbot_config",
    "remove_media_image",
    "send_markdown",
    "to_gscore_buttons",
    "upload_image",
]
