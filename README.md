# The English Tutor Skill

> **飞书 AI 口语陪练基座** — 你在即时通讯工具里的私人英语教练

飞书语音消息 + MiniMax/Piper TTS + SenseVoice ASR + 艾宾浩斯记忆系统。**所有模块按需选配**，填环境变量就启用，不填就静默跳过。

---

## 为什么是飞书语音

学英语最大的敌人不是内容，是**坚持**。背单词 App、视频课程都需要你主动空出时间坐下来学，光是「打开 App」这个动作就已经是一种心理负担。

语音消息则天然无摩擦——你每天打开飞书就能收到一条 AI 发来的英文语音，点击播放、跟读、回一句语音，整个练习就完成了。跟回微信消息一样自然。

---

## 功能模块

| 模块 | 说明 | 启用条件 |
|------|------|---------|
| 🎙️ 飞书语音推送 | 定时发送 TTS 语音到飞书，点击即可跟读 | 填飞书凭据 |
| 🔊 MiniMax TTS | 云端高音质语音合成（主方案） | 填 API Key |
| 📻 Piper 本地 TTS | 完全离线的语音合成兜底 | 填二进制路径 |
| 🎤 SenseVoice ASR | 本地语音识别，用户发语音回复 | 填模型目录 |
| 📊 多维表格记忆 | 单词记录 + 艾宾浩斯复习曲线 | 填表格凭据 |
| ⏰ 定时推送 | 08:00 / 12:00 / 20:00 自动练习 | 可选开启 |

---

## 快速开始

### 1. 环境要求

- Python 3.11+、Node.js 18+
- ffmpeg（语音格式转换）
- Linux/macOS（Piper 本地 TTS 仅支持 Linux x86_64）

### 2. 配置环境变量

全部为选填，按需配置：

```env
# 飞书（填了才发语音）
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_USER_OPEN_ID=ou_xxx

# MiniMax TTS（填了才有云端语音）
MINIMAX_API_KEY=sk-xxx
MINIMAX_TTS_VOICE_ID=male-qn-qingse

# Piper 本地 TTS（无云端 Key 时的兜底）
PIPER_BIN=/path/to/piper_phonemize
PIPER_MODEL=/path/to/en_US-lessac-medium.onnx

# SenseVoice ASR（填了才能语音输入）
SENSE_VOICE_MODEL_DIR=~/.local/share/sense-voice-model

# 多维表格（填了才有艾宾浩斯记忆）
BITABLE_APP_TOKEN=tbl_xxx
BITABLE_WORDS_TABLE_ID=tbl_xxx
BITABLE_CHAT_TABLE_ID=tbl_xxx
```

### 3. 下载模型（可选）

```bash
# SenseVoice ASR 模型
python3 scripts/download_model.py

# Piper TTS 模型
curl -L "https://hf-mirror.com/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx" \
  -o /path/to/en_US-lessac-medium.onnx
```

### 4. 环境检查

```bash
python3 scripts/check_env.py
```

---

## 工作流程

### 课程模式（定时触发）

```
定时 cron 触发 → LLM 生成跟读场景 → TTS 合成语音
→ 上传飞书 → 发送 audio 消息 → 等待用户跟读回复
```

### 交互模式（用户发消息）

```
用户发消息（文字/语音）→ ASR 转写 → 单词池筛选
→ LLM 场景对话 → TTS 合成语音 → 回复语音 + 文字
→ 记录到多维表格（可选）
```

---

## 艾宾浩斯复习

| 轮次 | 间隔 |
|------|------|
| 第 1 次 | 次日 |
| 第 2 次 | 3 天后 |
| 第 3 次 | 7 天后 |
| 第 4 次 | 15 天后 |
| 第 5 次+ | 掌握（不再提醒）|

---

## 上传单词表

**CSV 格式：**
```csv
word,pronunciation,meaning,example
commute,/kəˈmjuːt/,通勤,I commute by subway every day.
```

**纯文本格式：**
```
commute,通勤
subway,地铁
transfer,换乘
```

解析命令：
```bash
python3 scripts/wordlist_parser.py words.csv
```

---

## 项目结构

```
english-tutor/
├── SKILL.md              # Skill 完整文档
├── metadata.json         # 元数据与凭据声明
├── agent/
│   ├── config.js         # 配置加载（env 优先）
│   ├── agent.js          # 主流程：课程模式 + 交互模式
│   ├── minimax.js        # MiniMax TTS + Chat API
│   └── memory.js         # 多维表格记忆模块
├── scripts/
│   ├── feishu_voice.py   # 飞书语音发送
│   ├── transcribe.py     # ASR 语音转写
│   ├── download_model.py # 模型下载（含 SHA256 校验）
│   ├── check_env.py      # 环境检测
│   ├── config_manager.py # 配置管理
│   └── wordlist_parser.py # 单词表解析
├── references/
│   └── config-schema.md  # 完整配置参考
└── assets/
    └── wordlist_example.csv
```

---

## 安全设计

- 所有密钥通过环境变量注入，无硬编码
- `config.json` 敏感字段自动脱敏后落盘
- `download_model.py` 含 SHA256 校验，防止模型被篡改
- `config_manager.py` 终端输出自动掩码密钥
- 所有 subprocess 调用使用列表形式，无 `shell=True`

---

## License

MIT
