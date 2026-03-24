# Crude Oil Data Skill

Chevron 原油评价数据库 Claude Code Skill，包含 **1,557 种原油** 的评价数据。

## 数据概览

| 数据类型 | 记录数 |
|----------|--------|
| 原油基本信息 | 1,557 条 |
| 物理性质数据 | 1,557 条 |
| 粘度数据 | 4,052 条 |
| 轻组分分析 | 6,545 条 |

## 安装

```bash
git clone https://github.com/YOUR_USERNAME/crude-oil-skill.git ~/.claude/skills/crude-oil-data
```

## 配置（必需）

使用前必须配置凭据：

```bash
# 方式 1: 环境变量
export SUPABASE_URL="your-supabase-url"
export SUPABASE_ANON_KEY="your-anon-key"

# 方式 2: 配置文件
mkdir -p ~/.crude-oil-data
echo '{
  "supabase_url": "your-url",
  "supabase_anon_key": "your-key"
}' > ~/.crude-oil-data/config.json
```

## 使用

```
/crude-oil-data A1RTP140     # 按 ID 查询
/crude-oil-data Canada       # 按国家查询
/crude-oil-data High         # 按硫类型查询
```

## 获取凭据

联系维护者获取 Supabase URL 和 Anon Key。

## 许可证

MIT License
