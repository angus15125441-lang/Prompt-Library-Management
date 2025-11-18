# Prompt Library Management

个人 AI Prompt 知识库管理工具 - 轻量级本地解决方案

## 项目简介

这是一个用于存储、管理、搜索和标签化各类 AI Prompt 的命令行工具。支持完整的 CRUD 操作、全文搜索、多格式导入导出，帮助你构建个人 Prompt 知识库。

## 特性

- ✅ 完整的 CRUD 操作（添加、查看、更新、删除）
- ✅ SQLite FTS5 全文搜索
- ✅ 灵活的标签系统
- ✅ 多格式导入导出（JSON/Markdown/CSV）
- ✅ 统计分析功能
- ✅ 美化的命令行界面

## 快速开始

```bash
cd prompt-library
pip install -r requirements.txt
python3 prompt_manager.py init
python3 prompt_manager.py import --file examples/sample_prompts.json
python3 prompt_manager.py list
```

## 详细文档

请查看 [prompt-library/README.md](./prompt-library/README.md) 获取完整的使用文档。

## 项目结构

```
prompt-library/
├── prompt_manager.py      # 主程序（CLI 入口）
├── database.py            # 数据库操作
├── models.py              # 数据模型
├── export.py              # 导入导出
├── config.py              # 配置
├── requirements.txt       # 依赖
├── README.md              # 详细文档
└── examples/              # 示例数据
    ├── sample_prompts.json
    └── import_guide.md
```

## 技术栈

- Python 3.7+
- SQLite 3（FTS5 全文搜索）
- Click（CLI 框架）
- Rich（美化输出）

## 许可证

MIT