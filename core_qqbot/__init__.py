"""core_qqbot 内层包入口。

作为 GsCore 基础设施插件（meta plugin），比普通插件更早加载，
通过 `core_qqbot.api` 向业务插件统一提供 QQ 官方机器人相关能力。
"""

from gsuid_core.sv import Plugins

Plugins(
    name="core_qqbot",
    force_prefix=[],
    allow_empty_prefix=True,
    alias=["qqbot"],
)
