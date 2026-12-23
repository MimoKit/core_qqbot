---
layout: home

hero:
  name: core_qqbot
  text: GsCore 的 QQ 官方机器人基础元插件
  tagline: 统一收口 AppID / AppSecret、AccessToken 缓存、官方素材图库上传与 Markdown / 键盘构造发送，供业务插件直接调用。
  actions:
    - theme: brand
      text: 能力说明
      link: /core_qqbot
    - theme: alt
      text: GitHub
      link: https://github.com/MimoKit/core_qqbot

features:
  - icon: 🔑
    title: 凭证统一收口
    details: AppID 与 AppSecret 只在 core_qqbot 的 WebConsole 配置页填写一次，支持控制台脱敏，业务插件零重复配置。
  - icon: 🖼️
    title: 素材图库与配额管理
    details: 基于异步 httpx 执行三步预签名上传，内容 SHA-256 持久化台账自动去重，超额按 LRU 自动淘汰释放配额。
  - icon: 🪶
    title: 纯净内核分层
    details: core_qqbot.core 保持零依赖、无网络、不绑框架，所有运行时能力收口在 runtime 层。
  - icon: 📐
    title: 语法对齐官方平台
    details: 分隔线、下划线、图片尺寸、零宽空格与 @ 标签均按 QQ 开放平台规范生成。
  - icon: 🔌
    title: 标准化元插件接入
    details: 声明 kind="meta" 与 provides="qqbot"，支持 require_plugins / recommend_plugins 与 import_api。
  - icon: 🧪
    title: 可离线单测
    details: 核心语法、上传协议、按钮转换与运行时缓存均可通过单元测试离线验证。
---
