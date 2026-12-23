"""core_qqbot 默认配置定义。

所有 QQ 官方机器人相关的全局凭证与素材图库配置统一收口在本元插件中，
业务插件无需再各自保存 AppID / AppSecret。
"""

from gsuid_core.utils.plugins_config.models import GSC, GsIntConfig, GsStrConfig, GsBoolConfig

from ..core.media import MAX_IMAGES_PER_BOT

DEFAULT_API_BASE = "https://api.bot.qq.com"

KEY_APP_ID = "QQBotAppId"
KEY_APP_SECRET = "QQBotAppSecret"
KEY_API_BASE = "QQBotApiBase"
KEY_MEDIA_ENABLED = "QQBotMediaEnabled"
KEY_MEDIA_MAX_QUOTA = "QQBotMediaMaxQuota"

CONFIG_DEFAULT: dict[str, GSC] = {
    KEY_APP_ID: GsStrConfig(
        title="QQ 官方机器人 AppID",
        desc="QQ 开放平台分配的机器人 AppID，供所有接入 core_qqbot 的插件共用",
        data="",
    ),
    KEY_APP_SECRET: GsStrConfig(
        title="QQ 官方机器人 AppSecret",
        desc="QQ 开放平台分配的机器人密钥，已开启控制台脱敏显示",
        data="",
        secret=True,
    ),
    KEY_API_BASE: GsStrConfig(
        title="QQ 开放平台 API 地址",
        desc="默认 https://api.bot.qq.com，仅在需要自定义网关或测试环境时修改",
        data=DEFAULT_API_BASE,
    ),
    KEY_MEDIA_ENABLED: GsBoolConfig(
        title="启用官方素材图库上传",
        desc="开启后业务插件可通过 core_qqbot.api.ensure_media_image 上传本地图片并复用 qqbot-media:// 链接",
        data=True,
    ),
    KEY_MEDIA_MAX_QUOTA: GsIntConfig(
        title="素材图库配额上限",
        desc="单机器人保留的缓存素材上限（平台硬上限 100 张），超出后按最久未使用自动淘汰",
        data=MAX_IMAGES_PER_BOT,
        max_value=MAX_IMAGES_PER_BOT,
    ),
}
