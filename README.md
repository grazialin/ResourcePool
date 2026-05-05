# Renmai 人脉池

> 高质量人脉的本地优先 CRM · 10 年视野 · Markdown + 加密，永不锁定。

![macOS](https://img.shields.io/badge/macOS-12+-blue)
![Python](https://img.shields.io/badge/Python-3.9+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 关于 "Renmai" / About "Renmai"

**Renmai** (人脉, lit. "human pulse") doesn't translate cleanly into English. The closest English term is "social capital," but it's narrower than that.

Your renmai is your **personally cultivated network of meaningful relationships** — people you've invested in over years, who would take your call, whose calls you'd take. Unlike "contacts" or LinkedIn connections, renmai implies:

- **Long-term cultivation** — maintained over years or decades, not transactional
- **Mutual trust** — built through repeated reciprocity, not just acquaintance
- **Strategic value** — when you need a tax expert in Shanghai, your renmai is what you reach for
- **Obligation** — you tend to it, or it withers

中文里这就是"人脉"——不止是"认识的人"，而是"经过多年经营、能互相托付的关系网"。

This tool helps you cultivate a **renmai 池** — a curated, high-quality, decade-spanning relationship asset.

## 这是什么

普通通讯录是"信息存档"，这个工具是"关系运营"。它解决三个问题：

1. **录入要有仪式感** —— 只录"值得 10 年维护"的高质量人脉，不做全量采集。池子的稀缺性本身就是它的价值。
2. **召回要按"能力/领域"** —— 你需要"懂跨境税务的人"时，能立刻找到合适的对象。
3. **维护要给"做什么"建议** —— 不是干巴巴的"该联系老张了"，而是借助 LLM 读他的档案 + 互动日志，给出 2-3 条具体的触达由头、价值点、形式。

## 核心设计取向

- **高质量 > 数量** —— 起步规模 100 人以内，硬上限不超过 200 人
- **本地优先 + 加密** —— 数据不上云。`macOS FileVault` 加普通字段，`age` 加密最敏感的"私人判断"
- **Markdown + YAML frontmatter** —— 10 年视角下，纯文本格式生命力最强。即使工具不再维护，你的档案永远可读
- **CLI + GUI 共享同一份数据** —— 命令行录入快，桌面 app 浏览舒服，互不冲突

## 截图

<img width="510" height="596" alt="Renmai 人脉池 app icon" src="https://github.com/user-attachments/assets/28f4f104-5fd8-4fa7-bf9e-50c5bbf454c1" />

<img width="1537" height="1023" alt="Renmai 人脉池 主界面" src="https://github.com/user-attachments/assets/9e0a3ad0-dab1-4432-a780-7a442843bb32" />

## 快速开始

```bash
# 1. clone
git clone https://github.com/grazialin/renmai.git ~/renmai
cd ~/renmai

# 2. 一次性初始化（创建 venv、装依赖、生成 plist）
./setup.sh

# 3. 加 alias
echo 'alias rp="$HOME/renmai/tools/rp"' >> ~/.zshrc
source ~/.zshrc

# 4. 录入第一个人脉
rp new
```

> ⚠️ **位置建议**：放在 `~/renmai` 而不是 `~/Desktop` —— macOS 保护 Desktop 不让后台进程访问，会让每日自动提醒 `launchd` 跑不起来。

## 命令清单

| 场景 | 命令 |
|---|---|
| 社交后录入新人脉 | `rp new` |
| 见面/通话/微信交流后追加互动 | `rp log <name>` |
| 找一个能解决某领域问题的人 | `rp find <tag>` |
| 看今天该触达谁 | `rp due` |
| 给某人生成触达建议（需 API key） | `rp suggest <name>` |
| 加密敏感段落 | `rp encrypt <name>` |
| 解密查看 | `rp decrypt <name>` |

`rp find` 支持限维语法：`rp find capability:税务合规`、`rp find region:深圳`。

## 桌面应用

```bash
./tools/app/build_app.sh
open Renmai.app
```

首次运行会被 macOS Gatekeeper 拦（未签名）：右键 `Renmai.app` → "打开" → 弹窗里再点"打开"。之后就不会再问了。

界面包含：人脉卡片网格、今日待触达 banner、详情面板（含联系方式、互动日志、触达建议按钮）、新建人脉表单。

## 启用 LLM 触达建议（强烈推荐）

没有这个，系统只能告诉你"该联系老张了"，不能告诉你"老张上次提到女儿要申请美高，今天他朋友圈晒了游学照片，发条恭喜 + 推荐你看过的择校文章"——后者才是这个系统的灵魂。

```bash
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.zshrc
source ~/.zshrc
```

API key 申请：[console.anthropic.com](https://console.anthropic.com/)。每条建议成本约 0.005-0.02 美金，每天用 10 次约 1-2 元。

模型默认 `claude-sonnet-4-6`，开了提示缓存（系统 prompt 复用），同一批人脉触达建议成本进一步降低。

## 启用每日自动提醒（可选）

```bash
cp tools/com.resourcepool.daily.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.resourcepool.daily.plist
```

每天 9:00 自动跑 `rp due`，把"今日 N 人待触达"的 macOS 通知弹出来，详细列表写到 `reports/daily-YYYY-MM-DD.md`。

如果项目放在 `~/Desktop` 等受保护目录，launchd 会因 macOS Privacy 机制被阻挡，把项目移到 `~/renmai` 即可。

## 启用敏感字段加密（可选）

```bash
brew install age
rp encrypt --init   # 生成 keypair
rp encrypt 张三     # 把 ## 敏感 段加密到 private/zhang-san.md.age
rp decrypt 张三     # 解密查看
```

**重要**：备份 `tools/.age-key.txt` 到密码管理器/U盘。丢了所有 `.age` 文件就解不开了。

## 数据格式

每个人脉是一个 `people/<id>.md` 文件。文件头是 YAML frontmatter（结构化字段），文件体是 6 个固定 Markdown 段落。

```markdown
---
id: zhang-san
name: 张三
tier: A                  # S/A/B/C，决定维护节奏
tags:
  industry: [跨境电商, 支付]
  capability: [税务合规, 跨境结构]
  region: [深圳, 香港]
role: CFO
company: XX 科技
wechat: zhangsan_wx
phone: '13800138000'
email: zhang@example.com
preferred_channel: 工作日白天微信，紧急直接打电话
first_met: 2024-03-15
last_contact: 2026-04-26
source: 王五饭局
introducer: 王五
---

## 背景
（教育、经历、关键事件）

## 互动日志
- 2026-04-26 电话 / 30 分钟 / 聊了 IPO 进展
- 2024-03-15 首次见面 / 王五饭局

## 能为彼此做什么
- 他能帮我：跨境支付合规建议
- 我能帮他：海外品牌资源
- 共同兴趣：马拉松

## 待跟进
- [ ] 6 月深圳出差时约一次饭

## 偏好/性格
吃饭爱清淡，不喝白酒。

## 敏感
（建议用 `rp encrypt` 移到 private/，age 加密）
```

完整字段定义见 [SCHEMA.md](SCHEMA.md)。

## 维护节奏

| Tier | 含义 | 默认触达节奏 | 数量上限建议 |
|---|---|---|---|
| S | 决定 10 年走向的核心人脉 | 90 天 | ≤ 10 人 |
| A | 重要长期关系 | 180 天 | ≤ 30 人 |
| B | 一般维护 | 365 天 | ≤ 60 人 |
| C | 弱联系，节日打卡 | 730 天 | 不限 |

`rp due` / GUI "今日待触达" 检查 `今天 - last_contact ≥ cadence_days` 的人，排序后展示。

## 隐私设计

- 所有人脉数据在本地 Markdown 文件，**绝不上云**
- `.gitignore` 严格排除 `people/`, `private/`, `reports/`, `.age-key.txt` 等敏感目录——即使你 fork 这个仓库，你自己的人脉数据也不会被提交
- 敏感字段（"私人判断"段）用 [age](https://github.com/FiloSottile/age) 文件级加密，密钥永不离开你的设备
- API key 放 `~/.zshrc`，不进代码库

## 反共识取向

1. **不追求字段完整** —— Schema 里只有 `name` 和 `tier` 必填，其他都可空。摩擦低于一切
2. **不做全量采集** —— 决定不录某人和决定录某人价值相等。池子的稀缺性是它的价值
3. **维护提醒必须给"做什么"建议** —— 这是系统区别于普通 reminder 的核心
4. **数据格式 > 工具** —— 永远 Markdown + YAML，永不锁定。即使本工具不维护，你的 10 年积累永远可用
5. **隐私分级** —— 普通字段靠 FileVault 磁盘加密，仅"敏感"段单独 age 加密，避免日常使用摩擦

## 项目结构

```
renmai/
├── README.md
├── SCHEMA.md           # 字段定义 + 标签词表
├── LICENSE             # MIT
├── setup.sh            # 一次性初始化
├── people/             # 人脉档案（gitignored）
├── private/            # age 加密敏感笔记（gitignored）
├── reports/            # launchd 每日报告（gitignored）
├── templates/
│   └── person.md       # 新建模板
└── tools/
    ├── rp              # CLI 入口（bash wrapper）
    ├── rp.py           # CLI 入口（Python）
    ├── requirements.txt
    ├── commands/       # 各子命令
    │   ├── new.py
    │   ├── log.py
    │   ├── find.py
    │   ├── due.py
    │   ├── suggest.py
    │   └── encrypt.py
    ├── lib/
    │   ├── store.py    # 文件读写 + frontmatter 解析
    │   └── llm.py      # Anthropic API 调用
    ├── app/            # 桌面 GUI
    │   ├── server.py   # Flask 后端
    │   ├── launcher.py # pywebview 启动器
    │   ├── static/
    │   │   └── index.html
    │   ├── build_app.sh
    │   └── build_icon.py
    ├── daily-reminder.sh
    └── com.resourcepool.daily.plist.template
```

## 贡献

欢迎 issue 和 PR。特别欢迎以下方向：

- 关系图谱可视化（基于 `introducer` 字段）
- 价值流动追踪（"我引荐过 X 给 Y"、"X 帮我办过 Y"）
- 标签词表自动整理（合并同义、淘汰未用）
- 移动端入口（语音录入饭局后的人脉）
- Linux / Windows 适配

## License

MIT
