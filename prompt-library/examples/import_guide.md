# 导入导出指南

## 快速开始

### 导入示例数据

```bash
python3 prompt_manager.py import --file examples/sample_prompts.json
```

## 数据格式

### JSON 格式

导出的 JSON 文件格式如下：

```json
[
  {
    "title": "Prompt 标题",
    "content": "Prompt 完整内容",
    "category": "分类名称",
    "tags": ["标签1", "标签2", "标签3"],
    "description": "简短描述",
    "source": "来源",
    "rating": 5,
    "use_count": 0,
    "created_at": "2024-01-01T12:00:00",
    "updated_at": "2024-01-01T12:00:00"
  }
]
```

**注意**: 导入时 `id`、`use_count`、`created_at`、`updated_at` 会被忽略，由系统自动生成。

### CSV 格式

CSV 文件包含以下列：

```
ID,Title,Content,Category,Tags,Description,Source,Rating,Use Count,Created At,Updated At
```

**标签格式**: 多个标签用逗号分隔（如：`car,design,3d`）

## 导出示例

### 导出所有 Prompts 为 JSON
```bash
python3 prompt_manager.py export --format json --output all_prompts.json
```

### 导出特定分类为 Markdown
```bash
python3 prompt_manager.py export \
  --format markdown \
  --output automotive_prompts.md \
  --category automotive-design
```

### 导出特定标签为 CSV
```bash
python3 prompt_manager.py export \
  --format csv \
  --output car_prompts.csv \
  --tag car
```

## 导入示例

### 从 JSON 导入
```bash
python3 prompt_manager.py import --file backup.json
```

### 从 CSV 导入
```bash
python3 prompt_manager.py import --file prompts.csv --format csv
```

## 跨设备同步

### 步骤 1: 在设备 A 导出
```bash
python3 prompt_manager.py export --format json --output sync_$(date +%Y%m%d).json
```

### 步骤 2: 传输文件到设备 B

使用以下任一方式：
- 云存储（Dropbox, Google Drive）
- U盘
- 邮件附件
- Git 仓库

### 步骤 3: 在设备 B 导入
```bash
python3 prompt_manager.py import --file sync_20240101.json
```

## 批量备份脚本

创建 `backup.sh`：

```bash
#!/bin/bash
BACKUP_DIR="$HOME/prompt-backups"
mkdir -p $BACKUP_DIR

# 导出 JSON
python3 prompt_manager.py export \
  --format json \
  --output "$BACKUP_DIR/prompts_$(date +%Y%m%d_%H%M%S).json"

# 复制数据库文件
cp prompts.db "$BACKUP_DIR/prompts_$(date +%Y%m%d_%H%M%S).db"

echo "Backup completed!"
```

使用：
```bash
chmod +x backup.sh
./backup.sh
```

## 注意事项

1. **导入会添加新数据，不会覆盖现有数据**
   - 如果需要完全替换，先删除 `prompts.db` 再导入

2. **标签自动去重**
   - 相同的标签名会自动合并

3. **分类名称大小写敏感**
   - `automotive-design` 和 `Automotive-Design` 是不同的分类

4. **编码问题**
   - 确保 JSON/CSV 文件使用 UTF-8 编码

5. **大文件导入**
   - 导入大量 Prompts 时，系统会逐个确认
   - 可以按 Ctrl+C 中断导入
