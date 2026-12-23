"""在未安装 gsuid_core / httpx 的独立测试环境下提供最小 stub，便于运行全部单元测试。"""

from __future__ import annotations

import sys
import types
import importlib.util
from pathlib import Path
from dataclasses import field, dataclass

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if importlib.util.find_spec("gsuid_core") is None:
    import tempfile

    tmp_dir = Path(tempfile.gettempdir()) / "core_qqbot_test_data"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    gsuid_core = types.ModuleType("gsuid_core")
    sys.modules["gsuid_core"] = gsuid_core

    sv_mod = types.ModuleType("gsuid_core.sv")

    class _Plugins:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

    sv_mod.Plugins = _Plugins
    sys.modules["gsuid_core.sv"] = sv_mod

    bot_mod = types.ModuleType("gsuid_core.bot")

    class _Bot:
        pass

    bot_mod.Bot = _Bot
    sys.modules["gsuid_core.bot"] = bot_mod

    seg_mod = types.ModuleType("gsuid_core.segment")

    class _MessageSegment:
        @staticmethod
        def markdown(content: str, buttons: object = None) -> list[dict[str, object]]:
            frames: list[dict[str, object]] = [{"type": "markdown", "data": content}]
            if buttons:
                frames.append({"type": "buttons", "data": buttons})
            return frames

    seg_mod.MessageSegment = _MessageSegment
    sys.modules["gsuid_core.segment"] = seg_mod

    msg_models = types.ModuleType("gsuid_core.message_models")

    @dataclass
    class _GsButton:
        text: str
        data: str
        pressed_text: str | None = None
        style: int = 1
        action: int = -1
        permisson: int = 2
        specify_role_ids: list[str] = field(default_factory=list)
        specify_user_ids: list[str] = field(default_factory=list)
        unsupport_tips: str = "您的客户端暂不支持该功能, 请升级后适配..."

    msg_models.Button = _GsButton
    sys.modules["gsuid_core.message_models"] = msg_models

    data_store = types.ModuleType("gsuid_core.data_store")
    data_store.get_res_path = lambda name="": tmp_dir / name if name else tmp_dir
    sys.modules["gsuid_core.data_store"] = data_store

    pool_mod = types.ModuleType("gsuid_core.pool")

    def _to_thread(fn):
        async def _wrapper(*args: object, **kwargs: object):
            return fn(*args, **kwargs)

        return _wrapper

    pool_mod.to_thread = _to_thread
    sys.modules["gsuid_core.pool"] = pool_mod

    logger_mod = types.ModuleType("gsuid_core.logger")

    class _Logger:
        def warning(self, msg: str) -> None:
            pass

        def info(self, msg: str) -> None:
            pass

    logger_mod.logger = _Logger()
    sys.modules["gsuid_core.logger"] = logger_mod

    cfg_models = types.ModuleType("gsuid_core.utils.plugins_config.models")

    class _GsConfig:
        def __init__(
            self,
            title: str,
            desc: str,
            data: object,
            *,
            secret: bool = False,
            max_value: int | None = None,
        ) -> None:
            self.title = title
            self.desc = desc
            self.data = data
            self.secret = secret
            self.max_value = max_value

    cfg_models.GSC = _GsConfig
    cfg_models.GsStrConfig = _GsConfig
    cfg_models.GsBoolConfig = _GsConfig
    cfg_models.GsIntConfig = _GsConfig
    sys.modules["gsuid_core.utils.plugins_config.models"] = cfg_models

    gs_cfg = types.ModuleType("gsuid_core.utils.plugins_config.gs_config")

    class _StringConfig:
        def __init__(self, name: str, path: Path, default: dict[str, _GsConfig]) -> None:
            self.name = name
            self.path = path
            self.config = dict(default)

        def get_config(self, key: str) -> _GsConfig:
            return self.config[key]

        def set_config(self, key: str, value: object) -> None:
            self.config[key].data = value

    gs_cfg.StringConfig = _StringConfig
    sys.modules["gsuid_core.utils.plugins_config.gs_config"] = gs_cfg

if importlib.util.find_spec("httpx") is None:
    httpx_mod = types.ModuleType("httpx")

    class _Response:
        status_code: int = 200
        content: bytes = b""
        headers: dict[str, str] = {}

        def json(self) -> object:
            return {}

    class _AsyncClient:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        async def __aenter__(self) -> _AsyncClient:
            return self

        async def __aexit__(self, *args: object) -> None:
            pass

    httpx_mod.Response = _Response
    httpx_mod.AsyncClient = _AsyncClient
    sys.modules["httpx"] = httpx_mod
