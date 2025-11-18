# Prompt Library Manager

个人 AI Prompt 知识库管理工具，支持存储、搜索、标签化管理各类 AI Prompt。

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.7%2B-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

## 功能特性

- ✅ **完整的 CRUD 操作** - 添加、查看、更新、删除 Prompts
- ✅ **强大的全文搜索** - 基于 SQLite FTS5 的高性能搜索
- ✅ **灵活的标签系统** - 多标签支持、标签重命名和合并
- ✅ **多格式导入导出** - JSON、Markdown、CSV 格式支持
- ✅ **统计分析** - 分类分布、热门标签、评分统计
- ✅ **命令行界面** - 基于 Click 框架的友好 CLI
- ✅ **美化输出** - Rich 库提供的彩色表格和面板显示

## 快速开始

### 安装

```bash
cd prompt-library
pip install -r requirements.txt
```

**依赖包：**
- `click>=8.0.0` - CLI 框架
- `tabulate>=0.9.0` - 表格输出
- `rich>=13.0.0` - 美化 CLI 输出
- `python-dateutil>=2.8.0` - 日期处理

### 初始化数据库

```bash
python3 prompt_manager.py init
```

这将在当前目录创建 `prompts.db` SQLite 数据库文件。

### 导入示例数据

```bash
python3 prompt_manager.py import --file examples/sample_prompts.json
```

示例数据包含 10 个精选 Prompts，涵盖：
- 汽车设计（automotive-design）
- 代码助手（code-assistant）
- 写作辅助（writing）
- 研究分析（research）
- 图像生成（image-generation）

## 核心功能使用指南

### 1. 添加 Prompt

**交互式添加**（推荐新手）：
```bash
python3 prompt_manager.py add -i
```

**命令行添加**：
```bash
python3 prompt_manager.py add \
  --title "汽车设计prompt" \
  --content "详细的prompt内容..." \
  --category automotive-design \
  --tags "car,design,3d" \
  --description "用于生成汽车外观设计" \
  --source "自创" \
  --rating 5
```

**字段说明：**
- `--title` (必填): Prompt 标题
- `--content` (必填): 完整的 Prompt 内容
- `--category`: 分类（如：automotive-design, code-assistant）
- `--tags`: 标签，逗号分隔
- `--description`: 简短描述
- `--source`: 来源（如：自创、Claude对话、网络收集）
- `--rating`: 评分（1-5星）

### 2. 列出 Prompts

**列出所有 Prompts**：
```bash
python3 prompt_manager.py list
```

**按分类筛选**：
```bash
python3 prompt_manager.py list --category automotive-design
```

**按标签筛选**：
```bash
python3 prompt_manager.py list --tag car
```

**按评分筛选**：
```bash
python3 prompt_manager.py list --rating 4+
```

**组合筛选 + 分页**：
```bash
python3 prompt_manager.py list \
  --category automotive-design \
  --rating 4+ \
  --limit 10 \
  --offset 0
```

**输出格式**：
```bash
# 表格格式（默认）
python3 prompt_manager.py list --format table

# 简单列表
python3 prompt_manager.py list --format simple

# JSON 格式（便于脚本处理）
python3 prompt_manager.py list --format json > prompts.json
```

### 3. 查看 Prompt 详情

```bash
python3 prompt_manager.py show 1
```

**增加使用计数**：
```bash
python3 prompt_manager.py show 1 --increment-use
```

### 4. 搜索 Prompts

**全文搜索**（搜索标题、内容、描述）：
```bash
python3 prompt_manager.py search "car"
python3 prompt_manager.py search "futuristic design"
```

**高级搜索**（组合过滤）：
```bash
python3 prompt_manager.py search "design" \
  --category automotive-design \
  --tag 3d \
  --rating 4+
```

### 5. 更新 Prompt

```bash
python3 prompt_manager.py update 1 \
  --title "新标题" \
  --tags "新标签1,新标签2" \
  --rating 5
```

可更新的字段：`--title`、`--content`、`--category`、`--tags`、`--description`、`--source`、`--rating`

### 6. 删除 Prompt

**带确认提示**：
```bash
python3 prompt_manager.py delete 1
```

**强制删除**（无确认）：
```bash
python3 prompt_manager.py delete 1 -f
```

### 7. 标签管理

**列出所有标签**：
```bash
python3 prompt_manager.py tags
```

**按名称排序**：
```bash
python3 prompt_manager.py tags --sort name
```

**重命名标签**：
```bash
python3 prompt_manager.py tag-rename "old-tag" "new-tag"
```

**合并标签**：
```bash
python3 prompt_manager.py tag-merge "tag1,tag2,tag3" "merged-tag"
```

### 8. 导入导出

**导出为 JSON**：
```bash
# 导出所有
python3 prompt_manager.py export --format json --output all_prompts.json

# 按分类导出
python3 prompt_manager.py export \
  --format json \
  --output car_prompts.json \
  --category automotive-design
```

**导出为 Markdown**（便于阅读分享）：
```bash
python3 prompt_manager.py export \
  --format markdown \
  --output prompts.md
```

**导出为 CSV**：
```bash
python3 prompt_manager.py export --format csv --output prompts.csv
```

**从 JSON 导入**：
```bash
python3 prompt_manager.py import --file backup.json
```

**从 CSV 导入**：
```bash
python3 prompt_manager.py import --file prompts.csv --format csv
```

### 9. 统计分析

```bash
python3 prompt_manager.py stats
```

显示内容：
- 总 Prompt 数量
- 分类分布（带可视化条形图）
- 热门标签 Top 10
- 平均评分
- 最近添加的 Prompt 数量（7天内）

## 数据结构

每个 Prompt 包含以下字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | Integer | 唯一标识符（自动生成） |
| `title` | String | 标题（必填） |
| `content` | Text | 完整的 Prompt 内容（必填） |
| `category` | String | 分类（可选） |
| `tags` | Array | 标签列表（可选） |
| `description` | Text | 简短描述（可选） |
| `source` | String | 来源（可选） |
| `rating` | Integer | 评分 1-5（可选） |
| `use_count` | Integer | 使用次数（自动统计） |
| `created_at` | Timestamp | 创建时间（自动记录） |
| `updated_at` | Timestamp | 更新时间（自动更新） |

## 常见使用场景

### 场景 1：收集汽车设计 Prompts

```bash
# 添加新的汽车设计 prompt
python3 prompt_manager.py add -i
# 输入分类: automotive-design
# 输入标签: car, exterior, futuristic

# 查看所有汽车设计 prompts
python3 prompt_manager.py list --category automotive-design

# 搜索特定类型
python3 prompt_manager.py search "interior" --category automotive-design
```

### 场景 2：整理研究成果

```bash
# 导出某个分类的所有 prompts 为 Markdown
python3 prompt_manager.py export \
  --category research \
  --format markdown \
  --output research_prompts.md

# 分享给团队成员
```

### 场景 3：跨设备同步

```bash
# 设备 A：导出所有数据
python3 prompt_manager.py export --format json --output backup.json

# 传输 backup.json 到设备 B

# 设备 B：导入数据
python3 prompt_manager.py import --file backup.json
```

### 场景 4：按项目管理 Prompts

```bash
# 使用标签组织项目
python3 prompt_manager.py add \
  --title "项目A相关prompt" \
  --tags "project-a,research" \
  ...

# 查看特定项目的所有 prompts
python3 prompt_manager.py list --tag project-a
```

## 技术架构

### 技术栈
- **语言**: Python 3.7+
- **数据库**: SQLite 3（轻量级，无需配置）
- **CLI 框架**: Click
- **搜索引擎**: SQLite FTS5（全文搜索）
- **输出美化**: Rich、Tabulate

### 项目结构
```
prompt-library/
├── prompt_manager.py      # 主程序入口（CLI）
├── database.py            # 数据库操作封装
├── models.py              # 数据模型定义
├── export.py              # 导入导出功能
├── config.py              # 配置文件
├── requirements.txt       # Python 依赖
├── README.md              # 使用文档
├── prompts.db             # SQLite 数据库（自动生成）
└── examples/              # 示例数据
    └── sample_prompts.json
```

### 数据库设计

**prompts 表**：
```sql
CREATE TABLE prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    category TEXT,
    description TEXT,
    source TEXT,
    use_count INTEGER DEFAULT 0,
    rating INTEGER CHECK(rating >= 1 AND rating <= 5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**tags 表**：
```sql
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);
```

**prompt_tags 关联表**：
```sql
CREATE TABLE prompt_tags (
    prompt_id INTEGER,
    tag_id INTEGER,
    FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (prompt_id, tag_id)
);
```

**FTS5 全文搜索索引**：
```sql
CREATE VIRTUAL TABLE prompts_fts USING fts5(
    title, content, description,
    content='prompts',
    content_rowid='id'
);
```

## 配置选项

### 自定义数据库路径

通过环境变量指定数据库位置：
```bash
export PROMPT_DB_PATH=/path/to/custom/prompts.db
python3 prompt_manager.py init
```

### 默认分类

在 `config.py` 中定义的默认分类：
- `automotive-design` - 汽车设计相关
- `image-generation` - 图像生成通用
- `code-assistant` - 代码辅助
- `writing` - 写作相关
- `research` - 研究分析
- `other` - 其他

可以自由添加自定义分类。

## 最佳实践

### 标签命名规范
- 使用小写字母和连字符（如：`automotive-design`）
- 保持标签简洁（2-3个单词）
- 建立个人标签体系并保持一致性
- 定期使用 `tag-merge` 合并同义标签

### 分类策略
- 按用途分类：`code-assistant`、`writing`、`research`
- 按领域分类：`automotive-design`、`web-development`
- 按工具分类：`midjourney`、`claude`、`chatgpt`

### 内容管理
- 标题简明扼要，概括 Prompt 用途
- 在 `description` 中说明使用场景
- 定期更新 `rating` 反映实际效果
- 使用 `source` 标记来源，便于追溯

### 备份策略
```bash
# 每周备份一次
python3 prompt_manager.py export --format json --output backup_$(date +%Y%m%d).json

# 或直接备份数据库文件
cp prompts.db prompts_backup_$(date +%Y%m%d).db
```

## 故障排查

### 问题 1：导入失败 "Cannot uninstall blinker"
这是 Flask 依赖冲突问题。如果不使用 Web 界面，可以跳过 Flask 安装。
```bash
pip install click tabulate rich python-dateutil
```

### 问题 2：搜索中文无结果
SQLite FTS5 对中文分词支持有限。建议：
- 在 Prompt 内容中混用中英文
- 使用英文标签
- 或使用 `list` 命令配合过滤器

### 问题 3：数据库锁定错误
确保没有多个进程同时访问数据库。如果问题持续，重启终端。

## 后续计划

- [ ] Prompt 版本历史功能
- [ ] 使用频率分析和推荐
- [ ] Prompt 模板变量支持
- [ ] Web 界面（Flask）
- [ ] 云端同步（可选）
- [ ] 批量编辑功能
- [ ] 全文搜索中文分词优化

## 贡献指南

欢迎提交 Issues 和 Pull Requests！

## 许可证

MIT License

## 作者

Claude Code - AI Prompt Library Management Tool

---

**祝你构建强大的 Prompt 知识库！** 🚀
