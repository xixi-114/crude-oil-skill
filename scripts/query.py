#!/usr/bin/env python3
"""
原油数据库查询脚本
所有敏感信息通过环境变量或配置文件获取，不硬编码任何密钥
"""

import os
import json
import sys
from typing import Optional, List, Dict, Any
from pathlib import Path

try:
    import requests
except ImportError:
    print("请安装 requests: pip install requests")
    sys.exit(1)


class ConfigError(Exception):
    """配置错误"""
    pass


def load_config() -> tuple:
    """
    从环境变量或配置文件加载凭据
    不使用任何默认值或硬编码密钥
    """
    supabase_url = os.environ.get('SUPABASE_URL')
    supabase_key = os.environ.get('SUPABASE_ANON_KEY')

    # 如果环境变量未设置，尝试从配置文件加载
    if not supabase_url or not supabase_key:
        config_path = Path.home() / '.crude-oil-data' / 'config.json'
        if config_path.exists():
            with open(config_path) as f:
                config = json.load(f)
                supabase_url = config.get('supabase_url')
                supabase_key = config.get('supabase_anon_key')

    # 验证凭据是否存在
    if not supabase_url:
        raise ConfigError(
            "未配置 SUPABASE_URL\n"
            "请设置环境变量: export SUPABASE_URL='your-url'\n"
            "或创建配置文件: ~/.crude-oil-data/config.json"
        )

    if not supabase_key:
        raise ConfigError(
            "未配置 SUPABASE_ANON_KEY\n"
            "请设置环境变量: export SUPABASE_ANON_KEY='your-key'\n"
            "或创建配置文件: ~/.crude-oil-data/config.json"
        )

    return supabase_url, supabase_key


class CrudeOilDB:
    """原油数据库查询类"""

    def __init__(self):
        self.supabase_url, self.supabase_key = load_config()
        self.headers = {
            "apikey": self.supabase_key,
            "Authorization": f"Bearer {self.supabase_key}",
            "Content-Type": "application/json"
        }

    def _request(self, endpoint: str, params: Optional[Dict] = None) -> Any:
        """发送 API 请求"""
        url = f"{self.supabase_url}/rest/v1/{endpoint}"

        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"API 请求失败: {e}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"网络错误: {e}")
            return None

    def get_crude(self, crude_id: str) -> Optional[Dict]:
        """根据 ID 获取原油信息"""
        result = self._request("crude_oils", {"crude_id": f"eq.{crude_id}"})
        if result and len(result) > 0:
            crude = result[0]
            props = self._request("crude_properties", {"crude_id": f"eq.{crude_id}"})
            if props:
                crude['properties'] = props[0] if props else None
            return crude
        return None

    def search(self, keyword: str, limit: int = 10) -> List[Dict]:
        """搜索原油"""
        params = {
            "or": f"(crude_id.ilike.%25{keyword}%25,crude_name.ilike.%25{keyword}%25,country.ilike.%25{keyword}%25)",
            "limit": limit
        }
        return self._request("crude_oils", params) or []

    def filter_by_country(self, country: str) -> List[Dict]:
        """按国家筛选"""
        return self._request("crude_oils", {"country": f"eq.{country}"}) or []

    def filter_by_sulfur_type(self, sulfur_type: str) -> List[Dict]:
        """按硫类型筛选"""
        return self._request("crude_oils", {"sulfur_type": f"eq.{sulfur_type}"}) or []

    def filter_by_crude_type(self, crude_type: str) -> List[Dict]:
        """按原油类型筛选"""
        return self._request("crude_oils", {"crude_type": f"eq.{crude_type}"}) or []

    def get_viscosity(self, crude_id: str) -> List[Dict]:
        """获取粘度数据"""
        return self._request("viscosity_data", {
            "crude_id": f"eq.{crude_id}",
            "order": "temp_f.asc"
        }) or []

    def get_light_components(self, crude_id: str) -> List[Dict]:
        """获取轻组分数据"""
        return self._request("light_components", {
            "crude_id": f"eq.{crude_id}",
            "order": "content.desc"
        }) or []

    def stats(self) -> Dict:
        """获取数据库统计"""
        oils = self._request("crude_oils", {"select": "crude_id"})
        props = self._request("crude_properties", {"select": "id"})
        visc = self._request("viscosity_data", {"select": "id"})
        comp = self._request("light_components", {"select": "id"})

        return {
            "crude_oils": len(oils) if oils else 0,
            "properties": len(props) if props else 0,
            "viscosity": len(visc) if visc else 0,
            "light_components": len(comp) if comp else 0
        }


def format_crude_report(crude: Dict) -> str:
    """格式化原油报告"""
    lines = []
    lines.append(f"# {crude.get('crude_id', 'N/A')} - 原油评价数据\n")

    lines.append("## 基本信息\n")
    lines.append("| 属性 | 值 |")
    lines.append("|------|-----|")

    fields = [
        ('原油名称', 'crude_name'),
        ('产地国家', 'country'),
        ('地理区域', 'region'),
        ('硫类型', 'sulfur_type'),
        ('原油类型', 'crude_type'),
    ]

    for label, key in fields:
        value = crude.get(key, '-')
        lines.append(f"| **{label}** | {value} |")

    props = crude.get('properties')
    if props:
        lines.append("\n## 物理性质\n")
        lines.append("| 性质 | 数值 | 单位 |")
        lines.append("|------|------|------|")

        prop_fields = [
            ('API 重度', 'api_gravity', '°API'),
            ('硫含量', 'sulfur_content', 'wt%'),
            ('氮含量', 'nitrogen_content', 'ppm'),
            ('酸值', 'tan', 'mgKOH/g'),
        ]

        for label, key, unit in prop_fields:
            value = props.get(key)
            if value is not None:
                lines.append(f"| **{label}** | {value} | {unit} |")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("原油评价数据库查询工具\n")
        print("用法: python query.py <原油ID或关键词>")
        print("\n示例:")
        print("  python query.py A1RTP140")
        print("  python query.py Canada")
        print("  python query.py --stats")
        sys.exit(1)

    keyword = sys.argv[1]

    try:
        db = CrudeOilDB()
    except ConfigError as e:
        print(f"配置错误: {e}")
        sys.exit(1)

    if keyword == "--stats":
        stats = db.stats()
        print(f"数据库统计: {stats['crude_oils']} 种原油")
        return

    # 尝试按 ID 查询
    result = db.get_crude(keyword)
    if result:
        print(format_crude_report(result))
        return

    # 搜索
    results = db.search(keyword)
    if results:
        print(f"找到 {len(results)} 条结果:\n")
        for r in results[:10]:
            print(f"- {r.get('crude_id')}: {r.get('crude_name', 'N/A')} ({r.get('country', 'N/A')})")
    else:
        print(f"未找到匹配 '{keyword}' 的原油数据")


if __name__ == '__main__':
    main()
