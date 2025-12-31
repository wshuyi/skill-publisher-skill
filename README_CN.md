# Skill Publisher

[English](README.md) | [中文](README_CN.md)

> 一键将 Claude Code Skill 发布到 GitHub。自动隐私检查、双语文档、支持插件市场。

---

## 痛点分析

发布一个 Claude Code Skill 涉及很多繁琐步骤：

| 任务 | 手动工作量 |
|------|------------|
| 隐私检查 | 逐个文件查找 token/密钥 |
| 项目结构 | 创建目录，复制文件 |
| plugin.json | 手写配置文件 |
| README | 编写文档 |
| 双语文档 | 翻译所有内容 |
| Git 操作 | 初始化、提交、创建仓库、推送 |

**总计：每个 Skill 30-60 分钟**

### 隐藏风险

- 意外提交 API 密钥或 OAuth token
- 暴露个人文件路径（`/Users/你的用户名/`）
- 遗漏配置文件中的敏感数据

---

## 解决方案

本 Skill 自动化整个发布流程：

```
源 Skill
     ↓ 隐私扫描
     ↓ 收集用户信息
     ↓ 生成项目结构
     ↓ 创建双语文档
     ↓ Git 初始化并推送
发布到 GitHub
```

### 核心特性

- **隐私扫描器**：发布前检测 API 密钥、token、个人路径
- **双重安装**：同时支持 Git Clone 和插件市场
- **双语文档**：自动生成中英文 README
- **模板系统**：每次发布结构一致
- **一键发布**：从源文件到 GitHub 仅需几分钟

---

## 环境要求

| 要求 | 说明 |
|------|------|
| Claude Code | [claude.ai/code](https://claude.ai/code) |
| Python 3.9+ | 用于隐私检查脚本 |
| gh CLI | GitHub 命令行工具（`brew install gh`） |
| Git | 版本控制 |

---

## 安装方式

### 方式一：Git Clone（推荐）

```bash
git clone https://github.com/wshuyi/skill-publisher-skill.git
cp -r skill-publisher-skill/skills/skill-publisher ~/.claude/skills/
```

### 方式二：插件市场

```
/plugin marketplace add wshuyi/skill-publisher-skill
/plugin install skill-publisher@wshuyi/skill-publisher-skill
```

---

## 使用方法

### 自然语言

```
帮我把 my-skill 发布到 GitHub
```

```
Publish ~/.claude/skills/my-skill to GitHub
```

### Skill 命令

```
/skill-publisher ~/.claude/skills/my-skill
```

---

## 工作流程

```
[1/7] 定位 Skill 源文件
      → 找到 SKILL.md 及相关文件

[2/7] 隐私扫描（关键！）
      → 检查 API 密钥、token、个人路径
      → 发现高危问题则阻止发布

[3/7] 收集用户信息
      → GitHub 用户名
      → 许可证偏好
      → 项目描述

[4/7] 创建项目结构
      → .claude-plugin/plugin.json
      → skills/{name}/
      → docs/

[5/7] 生成文档
      → README.md（英文）
      → README_CN.md（中文）
      → LICENSE

[6/7] Git 初始化并推送
      → 初始化仓库
      → 通过 gh CLI 创建 GitHub 仓库
      → 推送到远程

[7/7] 输出安装说明
      → Git Clone 方式
      → 插件市场方式
```

---

## 隐私扫描器

内置扫描器检查以下内容：

| 类别 | 示例 | 严重程度 |
|------|------|----------|
| API 密钥 | `api_key=xxx`, `AKIA...` | 🔴 高危 |
| OAuth Token | `oauth_token: xxx` | 🔴 高危 |
| 私钥 | `-----BEGIN PRIVATE KEY-----` | 🔴 高危 |
| GitHub Token | `ghp_xxx`, `github_pat_xxx` | 🔴 高危 |
| 个人路径 | `/Users/用户名/` | 🟡 中危 |
| 邮箱地址 | `user@example.com` | 🟢 低危 |

### 手动运行

```bash
python ~/.claude/skills/skill-publisher/scripts/check_privacy.py /path/to/skill
```

---

## 内置模板

| 模板 | 用途 |
|------|------|
| `plugin.json.template` | 插件配置 |
| `README.md.template` | 英文文档 |
| `README_CN.md.template` | 中文文档 |
| `LICENSE-MIT.template` | MIT 许可证 |
| `gitignore.template` | Git 忽略规则 |

---

## 项目结构

```
skill-publisher-skill/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   └── skill-publisher/
│       ├── SKILL.md              # 核心指令
│       ├── scripts/
│       │   └── check_privacy.py  # 隐私扫描器
│       └── templates/
│           ├── plugin.json.template
│           ├── README.md.template
│           ├── README_CN.md.template
│           ├── LICENSE-MIT.template
│           └── gitignore.template
├── README.md
├── README_CN.md
└── LICENSE
```

---

## 经验教训

这个 Skill 源于真实的发布经验：

1. **必须扫描敏感信息** - 曾因读取配置文件而暴露 GitHub token
2. **个人路径泄露用户名** - `/Users/wsy/` 暴露身份
3. **双语文档很重要** - 显著扩大受众范围
4. **模板节省时间** - 所有 Skill 结构一致
5. **gh CLI 必不可少** - 比网页操作更快

---

## 常见问题

**Q: 如果隐私扫描发现问题怎么办？**
A: 高危问题会阻止发布。先修复，再重试。

**Q: 可以自定义模板吗？**
A: 可以！编辑 `~/.claude/skills/skill-publisher/templates/` 中的文件。

**Q: 支持私有仓库吗？**
A: 支持，在 gh 命令中将 `--public` 改为 `--private`。

**Q: 支持 Windows/Linux 吗？**
A: 隐私扫描器支持所有平台。完整流程已在 macOS 测试。

---

## 许可证

MIT License - 见 [LICENSE](LICENSE)

## 作者

[wshuyi](https://github.com/wshuyi)

---

## 贡献

- **Issues**：报告 Bug 或提出建议
- **PR**：欢迎贡献代码，特别是 Windows/Linux 测试
