"""基于 GsCore Bot 的 QQ 官方 Markdown / 按钮发送辅助。"""

from __future__ import annotations

from typing import Literal

from gsuid_core.bot import Bot
from gsuid_core.segment import MessageSegment
from gsuid_core.message_models import Button as GsButton

from ..core.keyboard import MAX_ROWS, MAX_BUTTONS_PER_ROW, Keyboard

_OFFICIAL_QQ_BOT_IDS = frozenset({"qq_bot", "qqbot", "qqgroup", "qqguild", "qq"})


def is_official_qq_bot(bot_id: str) -> bool:
    """判断给定 bot_id 是否属于 QQ 官方机器人适配器。"""
    return bot_id.strip().lower() in _OFFICIAL_QQ_BOT_IDS


def _map_style(style: int) -> Literal[0, 1]:
    return 0 if style == 0 else 1


def _map_action(action_type: int) -> Literal[-1, 0, 1, 2]:
    if action_type == 0:
        return 0
    if action_type == 1:
        return 1
    if action_type == 2:
        return 2
    return -1


def _map_permission(permission: dict[str, object]) -> Literal[0, 1, 2, 3]:
    raw_type = permission["type"] if "type" in permission else 2
    if raw_type == 0:
        return 0
    if raw_type == 1:
        return 1
    if raw_type == 3:
        return 3
    return 2


def _extract_str_list(mapping: dict[str, object], key: str) -> list[str]:
    if key not in mapping:
        return []
    raw = mapping[key]
    if not isinstance(raw, list):
        return []
    return [str(item) for item in raw]


def to_gscore_buttons(keyboard: Keyboard) -> list[list[GsButton]]:
    """将 `core.keyboard.Keyboard` 转换为 GsCore `MessageSegment.markdown` 所需的按钮二维列表。"""
    rows: list[list[GsButton]] = []
    for row in keyboard.rows[:MAX_ROWS]:
        mapped_row: list[GsButton] = []
        for btn in row[:MAX_BUTTONS_PER_ROW]:
            perm = btn.permission
            mapped_row.append(
                GsButton(
                    text=btn.label,
                    data=btn.data,
                    pressed_text=btn.visited_label or btn.label,
                    style=_map_style(btn.style),
                    action=_map_action(btn.action_type),
                    permisson=_map_permission(perm),
                    specify_role_ids=_extract_str_list(perm, "specify_role_ids"),
                    specify_user_ids=_extract_str_list(perm, "specify_user_ids"),
                    unsupport_tips=btn.unsupport_tips or "您的客户端暂不支持该功能, 请升级后适配...",
                )
            )
        if mapped_row:
            rows.append(mapped_row)
    return rows


async def send_markdown(
    bot: Bot,
    content: str,
    keyboard: Keyboard | None = None,
) -> None:
    """通过 GsCore Bot 发送 QQ 官方 Markdown 消息（可选附带按钮键盘）。"""
    buttons = to_gscore_buttons(keyboard) if keyboard else None
    await bot.send(MessageSegment.markdown(content, buttons=buttons))
