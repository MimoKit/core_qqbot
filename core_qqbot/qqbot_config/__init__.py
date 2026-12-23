"""core_qqbot 配置模块导出。"""

from .qqbot_config import qqbot_config
from .config_default import (
    KEY_APP_ID,
    KEY_API_BASE,
    CONFIG_DEFAULT,
    KEY_APP_SECRET,
    DEFAULT_API_BASE,
    KEY_MEDIA_ENABLED,
    KEY_MEDIA_MAX_QUOTA,
)

__all__ = [
    "CONFIG_DEFAULT",
    "DEFAULT_API_BASE",
    "KEY_API_BASE",
    "KEY_APP_ID",
    "KEY_APP_SECRET",
    "KEY_MEDIA_ENABLED",
    "KEY_MEDIA_MAX_QUOTA",
    "qqbot_config",
]
