"""core_qqbot 运行时发送与按钮转换测试。"""

from __future__ import annotations

import asyncio

from core_qqbot.core.keyboard import (
    link,
    command,
    callback,
    for_users,
    for_admins,
    make_keyboard,
)
from core_qqbot.runtime.sender import (
    send_markdown,
    to_gscore_buttons,
    is_official_qq_bot,
)


def test_is_official_qq_bot() -> None:
    assert is_official_qq_bot("qq_bot") is True
    assert is_official_qq_bot("QQBot") is True
    assert is_official_qq_bot("qqgroup") is True
    assert is_official_qq_bot("onebot") is False
    assert is_official_qq_bot("napcat") is False


def test_to_gscore_buttons_maps_action_and_permission() -> None:
    kb = make_keyboard(
        for_admins(command("抽一次", "今日老婆", visited_label="已抽")),
        for_users(callback("回调", "cb_1"), ["u1", "u2"]),
        link("文档", "https://example.com", style=0),
        per_row=2,
    )
    rows = to_gscore_buttons(kb)
    assert len(rows) == 2
    assert len(rows[0]) == 2
    assert len(rows[1]) == 1

    b0 = rows[0][0]
    assert b0.text == "抽一次"
    assert b0.data == "今日老婆"
    assert b0.pressed_text == "已抽"
    assert b0.action == 2
    assert b0.permisson == 1

    b1 = rows[0][1]
    assert b1.action == 1
    assert b1.permisson == 0
    assert b1.specify_user_ids == ["u1", "u2"]

    b2 = rows[1][0]
    assert b2.action == 0
    assert b2.style == 0
    assert b2.permisson == 2


def test_send_markdown_dispatches_expected_frames() -> None:
    from gsuid_core.bot import Bot

    sent: list[object] = []

    class _FakeBot(Bot):
        async def send(self, message: object) -> None:
            sent.append(message)

    kb = make_keyboard(command("再抽一次", "今日老婆"))
    asyncio.run(send_markdown(_FakeBot(), "# 标题", keyboard=kb))

    assert len(sent) == 1
    frames = sent[0]
    assert isinstance(frames, list)
    assert frames[0] == {"type": "markdown", "data": "# 标题"}
    assert frames[1]["type"] == "buttons"


def test_api_facade_exposes_core_config_and_runtime() -> None:
    from core_qqbot import api

    assert api.KEY_APP_ID == "QQBotAppId"
    assert api.KEY_APP_SECRET == "QQBotAppSecret"
    assert api.qqbot_config.get_config(api.KEY_APP_SECRET).secret is True
    assert callable(api.ensure_media_image)
    assert callable(api.send_markdown)
    assert api.md.title("ok") == "# ok"
