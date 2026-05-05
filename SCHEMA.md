# Schema — 字段定义与标签词表

## Frontmatter 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|:---:|---|
| `id` | string | ✓ | 文件名同步，slug 风格（拼音或英文，全小写，连字符分隔） |
| `name` | string | ✓ | 中文名 |
| `aliases` | list | | 别名/小名/英文名 |
| `tier` | enum | ✓ | `S` / `A` / `B` / `C` |
| `tags.industry` | list | | 行业 |
| `tags.capability` | list | | 能解决什么问题 |
| `tags.region` | list | | 地理 |
| `role` | string | | 当前职位/角色 |
| `company` | string | | 公司 |
| `first_met` | date | | 首次见面日期 (YYYY-MM-DD) |
| `last_contact` | date | | 上次有效互动日期 (YYYY-MM-DD) |
| `cadence_days` | int | | 维护节奏（天）。不填则按 tier 默认值 |
| `source` | string | | 怎么认识的（场合 / 引荐人） |
| `introducer` | string | | 引荐人姓名（指向另一个人脉的 id 或姓名） |
| `status` | enum | | `active` / `cooled` / `dormant` |
| `wechat` | string | | 微信号 |
| `phone` | string | | 手机号 |
| `email` | string | | 邮箱 |
| `linkedin` | string | | LinkedIn 主页 URL |
| `preferred_channel` | string | | 最佳触达方式备注（如"工作日白天微信，紧急电话"） |

### Tier 默认 cadence

| Tier | cadence_days |
|---|---|
| S | 90 |
| A | 180 |
| B | 365 |
| C | 730 |

## 标签词表

> 词表是开放式的，初期不强约束。每 3 个月做一次 review，合并同义、淘汰未使用。

### `industry`（行业归属）

跨境电商、SaaS、消费品、金融、地产、医疗、教育、能源、汽车、文娱、AI、芯片、生物科技、农业、餐饮、咨询、物流、地产、传媒、政府、公益、其他

### `capability`（能解决什么问题——召回主轴，最重要）

**专业服务类**
- 法律：合同、诉讼、合规、知识产权、跨境法律
- 税务：境内税务、跨境税务、税务筹划
- 财务：审计、CFO、融资、估值
- 投资：VC、PE、二级市场、家族办公室

**经营资源类**
- 渠道分销：线上、线下、海外
- 政府关系：央/省/市级
- 媒体公关：投放、危机处理
- 招聘人才：高管、技术、运营

**专业能力类**
- 技术：架构、AI/ML、产品、安全
- 品牌战略
- 行业专家：[具体行业]
- 创业陪伴：早期、中期

### `region`（地理）

北京、上海、深圳、广州、杭州、香港、台北、新加坡、东京、首尔、纽约、湾区、洛杉矶、伦敦、迪拜、其他

## Body 段落（每个 .md 文件保留这 6 个标题）

```markdown
## 背景
（教育、经历、关键事件、性格速描）

## 互动日志
（倒序时间线：日期 / 形式 / 地点 / 谈了什么 / 后续动作）

## 能为彼此做什么
- 他能帮我：…
- 我能帮他：…
- 共同兴趣：…

## 待跟进
- [ ] …

## 偏好/性格
（饮食、沟通方式、忌讳、不喜欢的话题）

## 敏感
（私人判断，不外传——这一段建议放 private/<id>.md.age 单独加密）
```

## 命名规范

- 文件名 `people/<id>.md`，`id` 用拼音/英文 slug，例如：
  - `zhang-san.md`
  - `michael-wang.md`
  - `lao-li-deshi-school.md`（同名时加区分）
- `id` 一旦确定不要改（其他人脉文件可能引用）
