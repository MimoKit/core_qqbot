<p align="center">
  <a href="https://github.com/MimoKit/core_qqbot">
    <img src="./ICON.png" width="256" alt="core_qqbot">
  </a>
</p>

<h1 align="center">core_qqbot 0.1.0</h1>
<h4 align="center">GsCore 的 QQ 官方机器人基础设施元插件（统一凭证、素材图库、Markdown 与按钮键盘）</h4>

<div align="center">
  <a href="https://docs.sayu-bot.com/" target="_blank">GsCore 文档</a> &nbsp; · &nbsp;
  <a href="./docs/core_qqbot.md">能力说明</a> &nbsp; · &nbsp;
  <a href="https://github.com/MimoKit/core_qqbot/issues">问题反馈</a> &nbsp; · &nbsp;
  <a href="https://github.com/MimoKit/core_qqbot/pulls">贡献代码</a>
</div>

> [!WARNING]
> 本仓库是 GsCore 元插件（`[tool.gsuid] kind = "meta"`，`provides = "qqbot"`），不是 NoneBot2 或其他 Bot 平台的独立插件。
> 业务插件应通过 `require_plugins` / `recommend_plugins` 声明依赖后，从 `core_qqbot.api` 导入使用。

## 提供的能力

- **统一机器人凭证与 WebConsole 配置**：`QQBotAppId`、`QQBotAppSecret`（控制台脱敏）、`QQBotApiBase`、`QQBotMediaEnabled`、`QQBotMediaMaxQuota` 统一收口在 `core_qqbot` 配置页（`data/core_qqbot/config.json`），业务插件无需重复填写
- **AccessToken 管理**：`get_access_token`（按 API 地址与 AppID 缓存，临过期 60 秒自动刷新，并发锁防击穿）、`clear_token_cache`
- **官方素材图库运行时**：`ensure_media_image`（三步预签名异步上传、内容 SHA-256 持久化台账 `media_cache.json` 自动去重、上传串行锁、超额按 LRU 自动淘汰）、`remove_media_image`、`HttpxMediaTransport`、`is_media_enabled` / `is_media_configured` / `is_media_ready`
- **纯标准库语法与协议内核（`core_qqbot.core`）**：
  - `md`：标题（两级）、粗体/斜体/粗斜体/下划线/删除线、行内与自动链接、带尺寸图片、`qqbot-media://` 引用、有序/无序列表、引用块、分隔线、零宽空格空行、内联指令按钮、@ 用户与 @ 全体、子频道跳转与系统表情
  - `keyboard`：链接 / 回调 / 指令三类按钮、权限限定、按行切分、字号设置
  - `media`：三步预签名上传协议、签名计算、错误码映射、列表解析与删除
  - `message`：Markdown 正文与键盘组装发送 payload
- **GsCore 发送辅助**：`is_official_qq_bot`、`to_gscore_buttons`、`send_markdown`

## 安装方式

将本仓库克隆到 GsCore 的 `plugins/core_qqbot` 目录（**目录名必须为 `core_qqbot`**，短路径导入依赖外层目录名），然后重启 GsCore：

```bash
cd gsuid_core/gsuid_core/plugins
git clone https://github.com/MimoKit/core_qqbot
```

启动后在 WebConsole 的 **`core_qqbot`** 配置页填写 `QQBotAppId` 与 `QQBotAppSecret` 即可。

## 插件接入方式

### 1. 在 `pyproject.toml` 中声明依赖

硬依赖（没装 `core_qqbot` 时本插件不该加载）：

```toml
[tool.gsuid]
require_plugins = [
    { id = "core_qqbot", min_version = "0.1.0", reason = "提供 QQ 官方机器人凭证、素材图库上传与 Markdown/按钮构造" },
]
```

软依赖（没装时可回退普通图文发送）：

```toml
[[tool.gsuid.recommend_plugins]]
id = "core_qqbot"
min_version = "0.1.0"
reason = "未安装时仅使用普通图文发送，无法使用 QQ 官方 Markdown 与素材图库"
default_checked = true
```

### 2. 通过稳定公开门面导入

硬依赖：

```python
from core_qqbot.api import md, command, make_keyboard, ensure_media_image, send_markdown, is_official_qq_bot

if is_official_qq_bot(ev.bot_id):
    asset = await ensure_media_image(png_bytes, "card.png")
    content = md.render(
        md.title("今日老婆"),
        asset.to_markdown(400, 300, alt="角色卡片"),
        md.mention(ev.user_id),
    )
    kb = make_keyboard(command("再抽一次", "今日老婆"))
    await send_markdown(bot, content, keyboard=kb)
```

软依赖（按 GsCore 规范使用 `import_api`，不要写 `try/except ImportError`）：

```python
from gsuid_core.meta_plugins import import_api

if import_api("core_qqbot") is None:
    await bot.send("未安装 core_qqbot，走普通图文发送")
    return

from core_qqbot.api import md, send_markdown
```

## WebConsole 配置项

| 配置键 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `QQBotAppId` | `str` | `""` | QQ 官方机器人 AppID（所有接入插件共用） |
| `QQBotAppSecret` | `str` | `""` | QQ 官方机器人 AppSecret（已开启控制台脱敏） |
| `QQBotApiBase` | `str` | `https://api.bot.qq.com` | QQ 开放平台 API 地址 |
| `QQBotMediaEnabled` | `bool` | `true` | 是否启用官方素材图库上传 |
| `QQBotMediaMaxQuota` | `int` | `100` | 单机器人保留的缓存素材上限（硬上限 100 张） |

## 平台约束备忘

- 标题只支持 `#` 与 `##` 两级；分隔线是 `***`；下划线是 `__`；连续空行需通过 `md.blank()` 插入零宽空格
- `md.image()` 要求显式正数宽高，否则长图会撑满屏幕
- `cmd_enter` 仅单聊可用；群聊与文字子频道只能用 `cmd_input`
- 群聊 `@全体` 需要机器人是管理员且**每群每自然日限 1 次**
- 单张素材上限 `10 MB`，单机器人最多 `100` 张有效素材，滑动有效期 `90` 天
- 上传直传时 `PUT` 的 `Content-Type` 必须与 `prepare` 声明完全一致，`ETag` 需去掉引号后再交给 `complete`

## 数据安全

> [!CAUTION]
> 提交 Issue、Pull Request 或日志前，请删除 `QQBotAppId`、`QQBotAppSecret`、`access_token` 以及包含真实用户 `openid` 的内容。

## 丨其他

- 详细能力与目录说明见 [docs/core_qqbot.md](./docs/core_qqbot.md)
- 如对本插件有功能建议或 Bug 报告，欢迎提交 Issue 或 Pull Request
- 开源协议：[MIT](./LICENSE)
