"""core_qqbot 运行时资源路径。

配置文件与素材缓存统一落在 gsuid_core/data/core_qqbot/ 下。
"""

from pathlib import Path

from gsuid_core.data_store import get_res_path

MAIN_PATH: Path = get_res_path("core_qqbot")
CONFIG_PATH: Path = MAIN_PATH / "config.json"
MEDIA_CACHE_PATH: Path = MAIN_PATH / "media_cache.json"

MAIN_PATH.mkdir(parents=True, exist_ok=True)
