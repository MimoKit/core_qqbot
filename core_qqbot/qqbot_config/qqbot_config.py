"""core_qqbot 插件配置实例。"""

from gsuid_core.utils.plugins_config.gs_config import StringConfig

from .config_default import CONFIG_DEFAULT
from ..utils.resource.RESOURCE_PATH import CONFIG_PATH

qqbot_config = StringConfig("core_qqbot", CONFIG_PATH, CONFIG_DEFAULT)
