---
name: crude-oil-data
description: Chevron 原油评价数据库查询工具。包含 1557 种原油的评价数据，可查询原油品质参数（API重度、硫含量、粘度等）、产地信息、轻组分分析数据。适用于石油化工行业专业人员查询原油性质。当用户询问原油性质、原油数据、API重度、硫含量、原油产地等信息时触发。
argument-hint: [原油ID或名称]
---

# 原油评价数据库 Skill

专业的原油评价数据库查询工具，包含 **1,557 种原油** 的物理化学性质、粘度数据、轻组分分析等信息。

## 数据概览

| 数据类型 | 记录数 |
|----------|--------|
| 原油基本信息 | 1,557 条 |
| 物理性质数据 | 1,557 条 |
| 粘度数据 | 4,052 条 |
| 轻组分分析 | 6,545 条 |

## 功能概述

- 查询原油基本信息（产地、类型、化学分类）
- 查询物理性质（API重度、硫含量、氮含量、倾点、酸值）
- 查询粘度数据（不同温度下的粘度曲线）
- 查询轻组分分析（苯、环己烷等组分含量）

## 使用方法

```
/crude-oil-data <原油ID或名称>
```

### 查询示例

```
/crude-oil-data A1RTP140     # 按 ID 查询
/crude-oil-data Canada       # 按国家查询
/crude-oil-data High         # 按硫类型查询
```

## 配置（必需）

使用前必须配置 Supabase 凭据：

### 方式 1: 环境变量

```bash
export SUPABASE_URL="your-supabase-url"
export SUPABASE_ANON_KEY="your-anon-key"
```

### 方式 2: 配置文件

创建 `~/.crude-oil-data/config.json`:

```json
{
  "supabase_url": "your-supabase-url",
  "supabase_anon_key": "your-anon-key"
}
```

## 获取凭据

如需使用此 Skill，请联系维护者获取：
- Supabase URL
- Anon Key（公开密钥，只读权限）

---

**数据来源**: Chevron 原油数据库
**维护者**: 联系获取访问凭据
