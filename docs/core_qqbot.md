# core_qqbot

> GsCore（早柚核心）的 **QQ 官方机器人基础设施元插件**（`kind = "meta"`，`provides = "qqbot"`）。
> 统一管理机器人凭证、AccessToken、官方素材图库上传以及 Markdown / 按钮键盘构造与发送。

## 分层设计

```text
core_qqbot/
├── __init__.py                 外层入口
├── __nest__.py                 启用嵌套加载
├── __meta_plugin__.py          元插件标记
├── pyproject.toml              kind = "meta" / provides = "qqbot"
├── ICON.png                    插件图标
├── tests/                      核心协议、按钮转换与 API 门面测试
└── core_qqbot/
    ├── __init__.py             声明 Plugins(name="core_qqbot", ...)
    ├── __full__.py             嵌套自动导入标记
    ├── version.py              版本号
    ├── core/                   纯标准库内核（无网络、无框架依赖）
    │   ├── md.py               Markdown 语法构造
    │   ├── keyboard.py         按钮与键盘 JSON
    │   ├── media.py            三步预签名上传协议与错误码映射
    │   └── message.py          发送 payload 组装
    ├── qqbot_config/           WebConsole 配置（data/core_qqbot/config.json）
    ├── utils/resource/         运行时数据与缓存路径常量
    ├── runtime/                异步 httpx 上传运行时、台账缓存与 Bot 发送封装
    └── api/                    唯一稳定对外门面（core_qqbot.api）
```

### 为什么要分层
- **`core/`** 只管语法、协议、签名与 JSON 结构，方便独立测试与复用。
- **`qqbot_config/`** 将 `AppID`、`AppSecret`、API 地址与素材配额统一收口到元插件自身，避免每个业务插件各存一份凭证、各刷一遍 Token、互相踩 100 张图库配额。
- **`runtime/`** 负责异步网络、Token 并发防击穿缓存、素材 SHA-256 持久化台账（`data/core_qqbot/media_cache.json`）、LRU 淘汰，以及将 `Keyboard` 转换为 GsCore `Button`。
- **`api/`** 对外提供统一导出；业务插件只依赖 `core_qqbot.api`。

## 接入指南

### 安装目录

元插件的短路径导入（`from core_qqbot.api import ...`）依赖外层目录名，克隆时请确保目录名为 `core_qqbot`：

```bash
cd gsuid_core/gsuid_core/plugins
git clone https://github.com/MimoKit/core_qqbot
```

### 配置项

在 WebConsole 的 `core_qqbot` 配置页填写：

- `QQBotAppId`：机器人 AppID
- `QQBotAppSecret`：机器人 AppSecret（已脱敏）
- `QQBotApiBase`：默认 `https://api.bot.qq.com`
- `QQBotMediaEnabled`：是否启用官方素材图库上传（默认 `true`）
- `QQBotMediaMaxQuota`：缓存素材上限（默认 `100`，平台硬上限 `100`）

### 硬依赖 vs 软依赖

- **硬依赖**：在业务插件 `pyproject.toml` 的 `[tool.gsuid]` 中填写 `require_plugins`，并直接在模块顶层导入 `from core_qqbot.api import ...`。
- **软依赖**：填写 `recommend_plugins`，调用前先用 `from gsuid_core.meta_plugins import import_api` 检查 `import_api("core_qqbot") is not None`，不要使用 `try/except ImportError`。

### 常用 API

| 符号 | 用途 |
| --- | --- |
| `md` | QQ 官方 Markdown 语法构造器 |
| `command` / `callback` / `link` / `make_keyboard` | 按钮与键盘构造 |
| `Message` / `markdown_payload` / `markdown_with_keyboard` | 发送 body 组装 |
| `ensure_media_image(data, file_name)` | 上传本地图片（自动复用缓存与 LRU 淘汰） |
| `remove_media_image(image_id)` | 删除平台素材并清理台账 |
| `get_access_token()` | 获取缓存中的机器人 `access_token` |
| `is_media_enabled()` / `is_media_configured()` / `is_media_ready()` | 查询图库开关与凭证状态 |
| `is_official_qq_bot(bot_id)` | 判断适配器是否属于 QQ 官方机器人 |
| `to_gscore_buttons(keyboard)` | 将 `Keyboard` 转为 GsCore `Button` 二维列表 |
| `send_markdown(bot, content, keyboard=None)` | 通过 GsCore `Bot` 发送 Markdown 与按钮 |

## 平台约束备忘

- 标题仅支持 `#` 与 `##` 两级；分隔线为 `***`；下划线为 `__`；多个空行需通过 `md.blank()` 插入零宽空格
- `md.image()` 必须传正数宽高，否则按原图铺满屏幕
- `cmd_enter` 仅单聊可用，群聊与文字子频道不可用
- 群聊 `@全体` 需管理员权限，且每个群每自然日限 1 次
- 单图上限 `10 MB`，单机器人最多 `100` 张有效素材，滑动过期 `90` 天
- 直传 `PUT` 的 `Content-Type` 必须与 `prepare` 一致；`ETag` 需剥掉引号后再提交 `complete`
- 素材链接绑定上传时的机器人，其他机器人引用会返回 `40035010`

## 许可

[MIT](../LICENSE)
