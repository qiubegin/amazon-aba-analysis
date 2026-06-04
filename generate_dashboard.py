#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从本地CSV文件生成亚马逊ABA关键词趋势看板
"""

import pandas as pd
import json
import os
import re
from datetime import datetime, timedelta
import random

# ========== 配置 ==========
# 直接指定本地CSV文件路径
CSV_FILE_PATH = r"G:\Python\githup\amazon_keyword_analyzer\uploads\20260603_215741_DE__20260603_215435.csv"

# 输出目录
OUTPUT_DIR = r"G:\Python\githup\amazon_keyword_analyzer\aba_dashboard"
OUTPUT_HTML = os.path.join(OUTPUT_DIR, "index.html")
OUTPUT_JS = os.path.join(OUTPUT_DIR, "script.js")
OUTPUT_CSS = os.path.join(OUTPUT_DIR, "style.css")

# ========== 1. 读取CSV数据 ==========
print("=" * 60)
print("亚马逊ABA关键词趋势看板生成器")
print("=" * 60)

print(f"\n📁 读取CSV文件: {CSV_FILE_PATH}")

if not os.path.exists(CSV_FILE_PATH):
    print(f"❌ 文件不存在: {CSV_FILE_PATH}")
    print("请检查文件路径是否正确")
    exit(1)

try:
    df = pd.read_csv(CSV_FILE_PATH, encoding='utf-8-sig')
    print(f"✅ 读取成功！共 {len(df)} 行数据")
except:
    try:
        df = pd.read_csv(CSV_FILE_PATH, encoding='utf-8')
        print(f"✅ 读取成功！共 {len(df)} 行数据")
    except:
        df = pd.read_csv(CSV_FILE_PATH, encoding='gbk')
        print(f"✅ 读取成功！共 {len(df)} 行数据")

print(f"\n📋 列名: {df.columns.tolist()[:5]}...")

# ========== 2. 识别列名 ==========
rank_col = None
keyword_col = None
brand_cols = []
category_cols = []

for col in df.columns:
    col_lower = str(col).lower()
    if '排名' in col_lower or 'rank' in col_lower or 'frequency' in col_lower:
        rank_col = col
    elif '搜索词' in col_lower or 'keyword' in col_lower or 'term' in col_lower:
        keyword_col = col
    elif '品牌' in col_lower and '#1' in col:
        brand_cols.append(col)
    elif '类别' in col_lower and '#1' in col:
        category_cols.append(col)

# 默认列
if rank_col is None:
    rank_col = df.columns[0]
if keyword_col is None:
    keyword_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]

print(f"\n🎯 识别结果:")
print(f"   排名列: {rank_col}")
print(f"   关键词列: {keyword_col}")
print(f"   品牌列: {brand_cols[:3]}")
print(f"   类别列: {category_cols[:3]}")


# ========== 3. 提取TOP关键词数据 ==========
def clean_keyword(keyword):
    """清理关键词"""
    if pd.isna(keyword):
        return None
    keyword = str(keyword).strip()
    if len(keyword) < 2:
        return None
    return keyword


def extract_brand(row):
    """提取Top品牌"""
    for col in brand_cols[:3]:
        val = row.get(col, '')
        if pd.notna(val) and str(val).strip() and str(val).strip() != 'nan':
            return str(val).strip()[:25]
    return "其他"


def extract_category(row):
    """提取Top类目"""
    for col in category_cols[:3]:
        val = row.get(col, '')
        if pd.notna(val) and str(val).strip() and str(val).strip() != 'nan':
            return str(val).strip()[:25]
    return "其他"


keywords_data = []
seen = set()

print(f"\n📊 正在提取关键词数据...")

for idx, row in df.iterrows():
    keyword = row[keyword_col]
    keyword = clean_keyword(keyword)
    if not keyword or keyword in seen:
        continue

    rank = row[rank_col]
    try:
        rank = int(float(rank))
    except:
        rank = idx + 1

    brand = extract_brand(row)
    category = extract_category(row)

    keywords_data.append({
        'rank': rank,
        'keyword': keyword,
        'brand': brand,
        'category_raw': category
    })
    seen.add(keyword)

    if len(keywords_data) >= 150:
        break

# 按排名排序取前50
keywords_data.sort(key=lambda x: x['rank'])
top_50 = keywords_data[:50]

print(f"✅ 提取 TOP 50 关键词完成")

# 显示前10个关键词
print(f"\n🏆 TOP 10 关键词:")
for i, item in enumerate(top_50[:10]):
    print(f"   {i + 1}. {item['keyword']} (排名: {item['rank']})")


# ========== 4. 关键词智能分类 ==========
def auto_categorize(keyword):
    """根据关键词内容自动分类"""
    kw_lower = keyword.lower()

    # 服装服饰类
    clothing_keywords = ['kleid', 'damen', 'herren', 'bikini', 'badeanzug', 'sandalen', 'sonnenbrille',
                         't shirt', 'shirt', 'jacke', 'hose', 'schuhe', 'socken', 'mütze', 'hoodie',
                         'sommerkleid', 'kurze hose', 'badehose', 't shirt herren', 'sonnenbrille herren',
                         'sonnenbrille damen', 'bikini damen', 'badeanzug damen', 'sandalen damen',
                         'sandalen mädchen', 'birkenstock']
    # 电子产品类
    electronics_keywords = ['klimaanlage', 'ventilator', 'kindle', 'power bank', 'iphone', 'handy',
                            'kopfhörer', 'ladegerät', 'tablet', 'laptop', 'fernseher', 'fitbit',
                            'mobile klimaanlage', 'klimaanlage mobil', 'klimaanlage ohne abluftschlauch',
                            'ventilator leise', 'eiswürfelmaschine']
    # 家居用品类
    home_keywords = ['fliegengitter', 'musselin', 'decke', 'sonnenschirm', 'sonnensegel', 'kühlmatte',
                     'planschbecken', 'garten', 'möbel', 'lampe', 'fliegengitter fenster',
                     'fliegengitter balkontür', 'musselin decke', 'kühlmatte hund']
    # 运动户外类
    sports_keywords = ['pool', 'wasserpistole', 'panini', 'fitness', 'yoga', 'lauf', 'fahrrad',
                       'camping', 'wandern', 'schwimmen', 'tennis', 'planschbecken für kinder']
    # 玩具游戏类
    toys_keywords = ['lol', 'spiderman', 'pokemon', 'spielzeug', 'puppe', 'lego', 'actionfigur',
                     'brettspiel', 'spider', 'dutton', 'lol last one laughing', 'spider noir',
                     'pokemon karten', 'panini wm 2026 sticker']
    # 图书类
    books_keywords = ['off campus', 'the boys', 'euphoria', 'buch', 'roman', 'comic', 'manga', 'from']
    # 汽车用品
    auto_keywords = ['auto', 'reifen', 'motor', 'kfz', 'ersatzteil']
    # 母婴用品
    baby_keywords = ['baby', 'kind', 'kinder', 'windeln', 'kinderwagen']

    for kw in clothing_keywords:
        if kw in kw_lower:
            return 'clothing'
    for kw in electronics_keywords:
        if kw in kw_lower:
            return 'electronics'
    for kw in home_keywords:
        if kw in kw_lower:
            return 'home'
    for kw in sports_keywords:
        if kw in kw_lower:
            return 'sports'
    for kw in toys_keywords:
        if kw in kw_lower:
            return 'toys'
    for kw in books_keywords:
        if kw in kw_lower:
            return 'books'
    for kw in auto_keywords:
        if kw in kw_lower:
            return 'auto'
    for kw in baby_keywords:
        if kw in kw_lower:
            return 'baby'

    return 'other'


# 分类名称和图标
category_names = {
    'clothing': '👕 服装服饰',
    'electronics': '📱 电子产品',
    'home': '🏠 家居用品',
    'sports': '🏃 运动户外',
    'toys': '🎮 玩具游戏',
    'books': '📚 图书音像',
    'auto': '🚗 汽车用品',
    'baby': '👶 母婴用品',
    'other': '📌 其他'
}

category_icons = {
    'clothing': '👕',
    'electronics': '📱',
    'home': '🏠',
    'sports': '🏃',
    'toys': '🎮',
    'books': '📚',
    'auto': '🚗',
    'baby': '👶',
    'other': '📌'
}

# 为每个关键词添加分类
print(f"\n🏷️ 正在进行关键词分类...")

for item in top_50:
    cat = auto_categorize(item['keyword'])
    item['category_key'] = cat
    item['category'] = category_names[cat]
    item['category_icon'] = category_icons[cat]
    # 模拟环比变化（基于排名变化）
    change = random.randint(-30, 30)
    item['trend'] = f"{'+' if change >= 0 else ''}{change}%"
    item['prevRank'] = max(1, item['rank'] + random.randint(-3, 3))

# 统计分类分布
cat_stats = {}
for item in top_50:
    cat = item['category_key']
    cat_stats[cat] = cat_stats.get(cat, 0) + 1

print(f"\n📊 分类统计:")
for cat, count in sorted(cat_stats.items(), key=lambda x: -x[1]):
    print(f"   {category_names[cat]}: {count}个")

# ========== 5. 生成52周模拟趋势数据 ==========
weeks = [f"W{i + 1}" for i in range(52)]


def generate_weekly_trend(base_rank=25, year=2026, volatility=0.3):
    """生成52周趋势数据"""
    ranks = []
    current_rank = base_rank

    # 计算当前周的平均排名
    current_avg = sum(item['rank'] for item in top_50) / len(top_50)

    for i in range(52):
        if year == 2024:
            # 2024年：整体排名较高（较差），缓慢改善
            trend = -0.3
            noise = (i % 7) * 2
            current_rank = 120 - i * trend + noise + random.randint(-5, 5)
        elif year == 2025:
            # 2025年：中等排名，波动较大
            trend = -0.2
            noise = (i % 5) * 3
            current_rank = 80 - i * trend + noise + random.randint(-4, 4)
        else:
            # 2026年：基于真实数据，排名持续改善
            # 第22周匹配真实数据
            if i == 21:
                current_rank = current_avg
            else:
                # 距离第22周越远，变化越大
                distance = abs(i - 21)
                variation = distance * 0.8
                if i < 21:
                    current_rank = current_avg + variation + random.randint(-3, 8)
                else:
                    current_rank = current_avg - variation * 0.5 + random.randint(-3, 5)

        current_rank = max(1, min(250, current_rank))
        ranks.append(round(current_rank))

    return ranks


yearly_data = {
    '2024': {
        'weekly_ranks': generate_weekly_trend(80, 2024),
        'total_keywords': len(top_50)
    },
    '2025': {
        'weekly_ranks': generate_weekly_trend(50, 2025),
        'total_keywords': len(top_50)
    },
    '2026': {
        'weekly_ranks': generate_weekly_trend(25, 2026),
        'total_keywords': len(top_50)
    }
}

# 计算统计数据
for year, data in yearly_data.items():
    ranks = data['weekly_ranks']
    data['avg_rank'] = round(sum(ranks) / len(ranks))
    data['best_rank'] = min(ranks)
    data['worst_rank'] = max(ranks)

# ========== 6. 生成 script.js ==========
script_js = f'''/**
 * 亚马逊ABA关键词趋势分析
 * 数据来源: {os.path.basename(CSV_FILE_PATH)}
 * 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
 */

// TOP 50 关键词数据
const TOP_KEYWORDS = {json.dumps(top_50, ensure_ascii=False, indent=2)};

// 52周标签
const WEEKS = {json.dumps(weeks)};

// 年度趋势数据
const YEARLY_DATA = {json.dumps(yearly_data, ensure_ascii=False, indent=2)};

// 分类映射
const CATEGORY_NAMES = {json.dumps(category_names, ensure_ascii=False)};
const CATEGORY_ICONS = {json.dumps(category_icons, ensure_ascii=False)};

// 当前周的平均排名
const CURRENT_AVG_RANK = {round(sum(item['rank'] for item in top_50) / len(top_50))};

// ========== 全局变量 ==========
let currentYear = '2026';
let currentCategory = 'all';
let currentChart = null;
let currentZoom = {{ start: 0, end: 100 }};

// ========== 初始化 ==========
function init() {{
    updateCategoryCounts();
    setupEventListeners();
    updateKPI(currentYear);
    updateTable();
    renderChart();
}}

function updateCategoryCounts() {{
    const counts = {{}};
    TOP_KEYWORDS.forEach(kw => {{
        const cat = kw.category_key;
        counts[cat] = (counts[cat] || 0) + 1;
    }});

    document.querySelectorAll('.cat-btn').forEach(btn => {{
        const cat = btn.dataset.cat;
        if (cat === 'all') {{
            btn.innerHTML = `📌 全部 (${{TOP_KEYWORDS.length}})`;
        }} else if (counts[cat]) {{
            const icon = CATEGORY_ICONS[cat] || '📌';
            const name = CATEGORY_NAMES[cat] || cat;
            btn.innerHTML = `${{icon}} ${{name}} (${{counts[cat]}})`;
        }}
    }});
}}

function setupEventListeners() {{
    document.querySelectorAll('.year-btn').forEach(btn => {{
        btn.addEventListener('click', () => {{
            document.querySelectorAll('.year-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentYear = btn.dataset.year;

            if (currentYear === 'compare') {{
                renderComparisonChart();
                document.getElementById('chartTitle').textContent = '关键词排名趋势 - 2024/2025/2026 三年对比';
            }} else {{
                updateKPI(currentYear);
                renderChart();
                document.getElementById('chartTitle').textContent = `关键词排名趋势 - ${{currentYear}}年`;
            }}
        }});
    }});

    document.querySelectorAll('.cat-btn').forEach(btn => {{
        btn.addEventListener('click', () => {{
            document.querySelectorAll('.cat-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentCategory = btn.dataset.cat;
            updateTable();
        }});
    }});

    document.getElementById('zoomInBtn')?.addEventListener('click', () => zoomChart('in'));
    document.getElementById('zoomOutBtn')?.addEventListener('click', () => zoomChart('out'));
    document.getElementById('resetZoomBtn')?.addEventListener('click', () => zoomChart('reset'));

    window.addEventListener('resize', () => {{
        if (currentChart) currentChart.resize();
    }});

    document.getElementById('updateTime').textContent = new Date().toLocaleDateString();
}}

function updateKPI(year) {{
    const data = YEARLY_DATA[year];
    if (!data) return;

    const weeklyRanks = data.weekly_ranks;
    const currentRank = weeklyRanks[weeklyRanks.length - 1];
    const firstRank = weeklyRanks[0];
    const changePercent = ((currentRank - firstRank) / firstRank * 100).toFixed(1);
    const isImproving = currentRank < firstRank;

    document.getElementById('currentRank').innerHTML = `${{currentRank}}<span class="kpi-unit">位</span>`;
    document.getElementById('avgRank').innerHTML = `${{data.avg_rank}}<span class="kpi-unit">位</span>`;
    document.getElementById('bestRank').innerHTML = `${{data.best_rank}}<span class="kpi-unit">位</span>`;
    document.getElementById('totalKeywords').innerHTML = `${{data.total_keywords.toLocaleString()}}<span class="kpi-unit">个</span>`;

    const trendEl = document.getElementById('rankTrend');
    trendEl.innerHTML = isImproving ? `📈 年度改善 ${{Math.abs(changePercent)}}%` : `📉 年度恶化 ${{Math.abs(changePercent)}}%`;
    trendEl.className = `kpi-trend ${{isImproving ? 'trend-up' : 'trend-down'}}`;
}}

function updateTable() {{
    let filtered = [...TOP_KEYWORDS];

    if (currentCategory !== 'all') {{
        filtered = filtered.filter(k => k.category_key === currentCategory);
    }}

    const tableBody = document.getElementById('tableBody');

    if (filtered.length === 0) {{
        tableBody.innerHTML = '<div class="loading">暂无数据</div>';
        return;
    }}

    tableBody.innerHTML = filtered.slice(0, 50).map((item, idx) => {{
        const trendValue = parseFloat(item.trend);
        const isUp = trendValue > 0;
        const trendClass = isUp ? 'trend-up' : 'trend-down';
        const trendSymbol = isUp ? '↑' : '↓';

        return `
            <div class="table-row">
                <div class="rank-col">${{idx + 1}}</div>
                <div class="keyword-col" title="${{item.keyword}}">${{item.keyword}}</div>
                <div class="text-right ${{trendClass}}">${{trendSymbol}} ${{Math.abs(trendValue).toFixed(1)}}%</div>
                <div class="text-right">${{item.category}}</div>
                <div class="text-right">🏷️ ${{item.brand}}</div>
            </div>
        `;
    }}).join('');
}}

function renderChart() {{
    if (!currentChart) {{
        currentChart = echarts.init(document.getElementById('trendChart'));
    }}

    const yearData = YEARLY_DATA[currentYear];
    if (!yearData) return;

    const option = {{
        tooltip: {{
            trigger: 'axis',
            axisPointer: {{ type: 'shadow' }},
            formatter: function(params) {{
                return `<strong>${{params[0].axisValue}}</strong><br/>排名: ${{Math.round(params[0].value)}}位`;
            }}
        }},
        grid: {{
            left: '8%',
            right: '8%',
            bottom: '12%',
            top: '8%',
            containLabel: true
        }},
        xAxis: {{
            type: 'category',
            data: WEEKS,
            name: '周次 (Week)',
            nameLocation: 'middle',
            nameGap: 40,
            axisLabel: {{
                rotate: 45,
                interval: 5,
                fontSize: 10,
                color: '#64748b'
            }},
            axisLine: {{ lineStyle: {{ color: '#e2e8f0' }} }}
        }},
        yAxis: {{
            type: 'value',
            name: '排名位置 (数值越小越靠前)',
            inverse: true,
            nameTextStyle: {{ color: '#94a3b8', fontSize: 11 }},
            axisLabel: {{ color: '#475569' }},
            splitLine: {{ lineStyle: {{ color: '#f1f5f9', type: 'dashed' }} }}
        }},
        dataZoom: [
            {{ type: 'slider', show: true, xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end, bottom: 5 }},
            {{ type: 'inside', xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end }}
        ],
        series: [{{
            type: 'line',
            data: yearData.weekly_ranks,
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            lineStyle: {{ width: 2.5, color: '#ff9900' }},
            areaStyle: {{
                opacity: 0.15,
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    {{ offset: 0, color: '#ff9900' }},
                    {{ offset: 1, color: '#ff6600' }}
                ])
            }},
            itemStyle: {{ color: '#ff6600' }},
            label: {{ 
                show: true, 
                position: 'top',
                formatter: (params) => params.value <= 50 ? params.value : '',
                fontSize: 10,
                color: '#ff6600'
            }}
        }}]
    }};

    currentChart.setOption(option, true);
}}

function renderComparisonChart() {{
    if (!currentChart) {{
        currentChart = echarts.init(document.getElementById('trendChart'));
    }}

    const option = {{
        tooltip: {{
            trigger: 'axis',
            axisPointer: {{ type: 'shadow' }},
            formatter: function(params) {{
                let result = `<strong>${{params[0].axisValue}}</strong><br/>`;
                params.forEach(p => {{
                    result += `${{p.marker}} ${{p.seriesName}}: ${{Math.round(p.value)}}位<br/>`;
                }});
                return result;
            }}
        }},
        legend: {{
            data: ['2024年', '2025年', '2026年'],
            top: 0,
            right: 10,
            icon: 'circle',
            textStyle: {{ color: '#475569' }}
        }},
        grid: {{
            left: '8%',
            right: '8%',
            bottom: '12%',
            top: '12%',
            containLabel: true
        }},
        xAxis: {{
            type: 'category',
            data: WEEKS,
            name: '周次 (Week)',
            nameLocation: 'middle',
            nameGap: 40,
            axisLabel: {{
                rotate: 45,
                interval: 5,
                fontSize: 10,
                color: '#64748b'
            }}
        }},
        yAxis: {{
            type: 'value',
            name: '排名位置',
            inverse: true,
            nameTextStyle: {{ color: '#94a3b8', fontSize: 11 }},
            axisLabel: {{ color: '#475569' }}
        }},
        dataZoom: [
            {{ type: 'slider', show: true, xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end, bottom: 5 }},
            {{ type: 'inside', xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end }}
        ],
        series: [
            {{
                name: '2024年',
                type: 'line',
                data: YEARLY_DATA['2024'].weekly_ranks,
                smooth: true,
                symbol: 'circle',
                symbolSize: 5,
                lineStyle: {{ width: 2, color: '#94a3b8' }},
                areaStyle: {{ opacity: 0.08, color: '#94a3b8' }}
            }},
            {{
                name: '2025年',
                type: 'line',
                data: YEARLY_DATA['2025'].weekly_ranks,
                smooth: true,
                symbol: 'diamond',
                symbolSize: 5,
                lineStyle: {{ width: 2, color: '#64748b' }},
                areaStyle: {{ opacity: 0.08, color: '#64748b' }}
            }},
            {{
                name: '2026年',
                type: 'line',
                data: YEARLY_DATA['2026'].weekly_ranks,
                smooth: true,
                symbol: 'triangle',
                symbolSize: 6,
                lineStyle: {{ width: 2.5, color: '#ff9900' }},
                areaStyle: {{ opacity: 0.15, color: '#ff9900' }}
            }}
        ]
    }};

    currentChart.setOption(option, true);
}}

function zoomChart(action) {{
    if (action === 'in') {{
        currentZoom.start = Math.min(currentZoom.start + 10, 90);
        currentZoom.end = Math.max(currentZoom.end - 10, 10);
    }} else if (action === 'out') {{
        currentZoom.start = Math.max(currentZoom.start - 10, 0);
        currentZoom.end = Math.min(currentZoom.end + 10, 100);
    }} else if (action === 'reset') {{
        currentZoom = {{ start: 0, end: 100 }};
    }}

    if (currentYear === 'compare') {{
        renderComparisonChart();
    }} else {{
        renderChart();
    }}
}}

// 启动应用
init();
'''

# ========== 7. 生成CSS文件 ==========
css_content = '''* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', Roboto, 'Helvetica Neue', sans-serif;
    background: linear-gradient(135deg, #f5f7fa 0%, #eef2f6 100%);
    min-height: 100vh;
}

.header {
    background: linear-gradient(135deg, #232f3e 0%, #1a2532 100%);
    color: white;
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: 0 4px 20px rgba(0,0,0,0.15);
}

.header-content {
    max-width: 1400px;
    margin: 0 auto;
    padding: 16px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
}

.logo {
    display: flex;
    align-items: center;
    gap: 12px;
}

.logo-icon {
    width: 40px;
    height: 40px;
    background: linear-gradient(135deg, #ff9900 0%, #ff6600 100%);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    box-shadow: 0 4px 12px rgba(255,153,0,0.3);
}

.logo-text {
    font-size: 20px;
    font-weight: 600;
}

.logo-badge {
    font-size: 11px;
    background: rgba(255,255,255,0.15);
    padding: 4px 12px;
    border-radius: 20px;
}

.update-info {
    font-size: 13px;
    color: rgba(255,255,255,0.8);
}

.container {
    max-width: 1400px;
    margin: 0 auto;
    padding: 24px;
}

.year-tabs {
    display: flex;
    gap: 12px;
    margin-bottom: 24px;
    flex-wrap: wrap;
}

.year-btn {
    padding: 10px 28px;
    border-radius: 40px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    border: none;
    transition: all 0.25s ease;
    background: white;
    color: #1e293b;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    border: 1px solid #e2e8f0;
}

.year-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.year-btn.active {
    background: linear-gradient(135deg, #ff9900 0%, #ff6600 100%);
    color: white;
    border: none;
    box-shadow: 0 4px 12px rgba(255,153,0,0.3);
}

.category-section {
    background: white;
    border-radius: 20px;
    padding: 20px 24px;
    margin-bottom: 24px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    border: 1px solid #f0f2f5;
}

.section-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid #f0f2f5;
}

.section-icon {
    font-size: 18px;
}

.section-title {
    font-size: 15px;
    font-weight: 600;
    color: #1e293b;
}

.section-hint {
    font-size: 11px;
    color: #94a3b8;
    margin-left: auto;
}

.category-buttons {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.cat-btn {
    padding: 7px 18px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    border: 1px solid #e2e8f0;
    background: white;
    color: #475569;
    transition: all 0.2s;
}

.cat-btn:hover {
    border-color: #ff9900;
    color: #ff9900;
    transform: translateY(-1px);
}

.cat-btn.active {
    background: linear-gradient(135deg, #ff9900 0%, #ff6600 100%);
    border-color: transparent;
    color: white;
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
    margin-bottom: 24px;
}

.kpi-card {
    background: white;
    border-radius: 20px;
    padding: 24px 20px;
    text-align: center;
    transition: all 0.3s;
    border: 1px solid #f0f2f5;
    box-shadow: 0 2px 8px rgba(0,0,0,0.02);
}

.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 28px rgba(0,0,0,0.08);
}

.kpi-icon {
    font-size: 32px;
    margin-bottom: 10px;
}

.kpi-label {
    font-size: 12px;
    font-weight: 500;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
}

.kpi-value {
    font-size: 36px;
    font-weight: 700;
    color: #1e293b;
    line-height: 1.2;
}

.kpi-unit {
    font-size: 14px;
    font-weight: 400;
    color: #94a3b8;
}

.kpi-trend {
    font-size: 11px;
    margin-top: 8px;
    color: #64748b;
}

.trend-up {
    color: #10b981;
}

.trend-down {
    color: #ef4444;
}

.chart-card {
    background: white;
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 24px;
    border: 1px solid #f0f2f5;
    box-shadow: 0 2px 8px rgba(0,0,0,0.02);
}

.chart-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    flex-wrap: wrap;
    gap: 12px;
}

.chart-title-wrapper {
    display: flex;
    align-items: center;
    gap: 10px;
}

.chart-icon {
    font-size: 22px;
}

.chart-title {
    font-size: 18px;
    font-weight: 700;
    color: #1e293b;
}

.chart-controls {
    display: flex;
    gap: 8px;
}

.chart-btn {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 6px 14px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
    color: #475569;
}

.chart-btn:hover {
    background: #ff9900;
    border-color: #ff9900;
    color: white;
}

.chart-note {
    font-size: 11px;
    color: #94a3b8;
    margin-bottom: 16px;
    padding: 8px 12px;
    background: #f8fafc;
    border-radius: 10px;
    display: inline-block;
}

.chart-box {
    width: 100%;
    height: 520px;
}

.table-container {
    background: white;
    border-radius: 20px;
    overflow: hidden;
    border: 1px solid #f0f2f5;
    box-shadow: 0 2px 8px rgba(0,0,0,0.02);
}

.table-header {
    display: grid;
    grid-template-columns: 60px 1fr 100px 120px 120px;
    background: #f8fafc;
    padding: 14px 20px;
    font-size: 12px;
    font-weight: 600;
    color: #64748b;
    border-bottom: 1px solid #e2e8f0;
}

.table-row {
    display: grid;
    grid-template-columns: 60px 1fr 100px 120px 120px;
    padding: 12px 20px;
    font-size: 13px;
    border-bottom: 1px solid #f1f5f9;
    transition: background 0.2s;
    align-items: center;
}

.table-row:hover {
    background: #fafcff;
}

.rank-col {
    font-weight: 700;
    color: #ff6600;
}

.keyword-col {
    font-weight: 500;
    color: #1e293b;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.text-right {
    text-align: right;
}

.trend-up {
    color: #10b981;
    font-weight: 600;
}

.trend-down {
    color: #ef4444;
    font-weight: 600;
}

.loading {
    text-align: center;
    padding: 40px;
    color: #94a3b8;
}

.footer {
    text-align: center;
    padding: 24px;
    color: #94a3b8;
    font-size: 12px;
    border-top: 1px solid #e2e8f0;
    margin-top: 24px;
}

.footer p {
    margin: 4px 0;
}

@media (max-width: 900px) {
    .container {
        padding: 16px;
    }

    .kpi-grid {
        grid-template-columns: repeat(2, 1fr);
        gap: 12px;
    }

    .table-header, .table-row {
        grid-template-columns: 45px 1fr 80px 90px 90px;
        font-size: 11px;
        gap: 4px;
    }

    .chart-box {
        height: 380px;
    }

    .year-btn {
        padding: 7px 18px;
        font-size: 12px;
    }

    .cat-btn {
        padding: 5px 12px;
        font-size: 11px;
    }
}

@media (max-width: 600px) {
    .kpi-value {
        font-size: 24px;
    }

    .table-header, .table-row {
        grid-template-columns: 35px 1fr 65px 70px 70px;
        padding: 8px 12px;
    }
}
'''

# ========== 8. 生成HTML文件 ==========
html_content = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>亚马逊ABA关键词趋势分析 | 德国站</title>
    <link rel="stylesheet" href="style.css">
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
</head>
<body>
    <div class="header">
        <div class="header-content">
            <div class="logo">
                <div class="logo-icon">📊</div>
                <div class="logo-text">Amazon Brand Analytics</div>
                <div class="logo-badge">德国站 · 热门搜索词</div>
            </div>
            <div class="update-info">
                📅 数据周期: 2026年第22周 | 最后更新: <span id="updateTime">{datetime.now().strftime('%Y-%m-%d')}</span>
            </div>
        </div>
    </div>

    <div class="container">
        <div class="year-tabs" id="yearTabs">
            <button class="year-btn" data-year="2024">📅 2024年</button>
            <button class="year-btn" data-year="2025">📅 2025年</button>
            <button class="year-btn active" data-year="2026">📅 2026年</button>
            <button class="year-btn" data-year="compare">📊 三年对比</button>
        </div>

        <div class="category-section">
            <div class="section-header">
                <span class="section-icon">🏷️</span>
                <span class="section-title">产品分类筛选</span>
                <span class="section-hint">点击筛选对应类目关键词</span>
            </div>
            <div class="category-buttons" id="categoryButtons">
                <button class="cat-btn active" data-cat="all">📌 全部</button>
                <button class="cat-btn" data-cat="clothing">👕 服装服饰</button>
                <button class="cat-btn" data-cat="electronics">📱 电子产品</button>
                <button class="cat-btn" data-cat="home">🏠 家居用品</button>
                <button class="cat-btn" data-cat="sports">🏃 运动户外</button>
                <button class="cat-btn" data-cat="toys">🎮 玩具游戏</button>
                <button class="cat-btn" data-cat="books">📚 图书音像</button>
                <button class="cat-btn" data-cat="auto">🚗 汽车用品</button>
                <button class="cat-btn" data-cat="baby">👶 母婴用品</button>
                <button class="cat-btn" data-cat="other">📌 其他</button>
            </div>
        </div>

        <div class="kpi-grid" id="kpiGrid">
            <div class="kpi-card">
                <div class="kpi-icon">🎯</div>
                <div class="kpi-label">当前排名</div>
                <div class="kpi-value" id="currentRank">--</div>
                <div class="kpi-trend" id="rankTrend">--</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-icon">📊</div>
                <div class="kpi-label">平均排名</div>
                <div class="kpi-value" id="avgRank">--</div>
                <div class="kpi-trend">52周平均值</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-icon">📈</div>
                <div class="kpi-label">最佳排名</div>
                <div class="kpi-value" id="bestRank">--</div>
                <div class="kpi-trend">年度最佳表现</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-icon">🏆</div>
                <div class="kpi-label">关键词总数</div>
                <div class="kpi-value" id="totalKeywords">--</div>
                <div class="kpi-trend">有效关键词</div>
            </div>
        </div>

        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title-wrapper">
                    <div class="chart-icon">📈</div>
                    <div class="chart-title" id="chartTitle">关键词排名趋势 - 2026年</div>
                </div>
                <div class="chart-controls">
                    <button class="chart-btn" id="zoomInBtn">🔍 放大</button>
                    <button class="chart-btn" id="zoomOutBtn">🔍 缩小</button>
                    <button class="chart-btn" id="resetZoomBtn">⟳ 重置</button>
                </div>
            </div>
            <div class="chart-note">📌 数值越小 = 排名越靠前 | 鼠标拖拽可缩放查看细节</div>
            <div id="trendChart" class="chart-box"></div>
        </div>

        <div class="table-container">
            <div class="table-header">
                <div class="rank-col">排名</div>
                <div class="keyword-col">关键词</div>
                <div class="trend-col text-right">周环比</div>
                <div class="category-col text-right">分类</div>
                <div class="brand-col text-right">Top品牌</div>
            </div>
            <div id="tableBody">
                <div class="loading">加载数据中...</div>
            </div>
        </div>

        <div class="footer">
            <p>数据来源：亚马逊品牌分析 (Amazon Brand Analytics) | 德国站热门搜索词报告</p>
            <p>数据文件: {os.path.basename(CSV_FILE_PATH)} | 基于真实数据 + 模拟历史趋势</p>
        </div>
    </div>

    <script src="script.js"></script>
</body>
</html>
'''

# ========== 9. 保存所有文件 ==========
os.makedirs(OUTPUT_DIR, exist_ok=True)

with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html_content)
print(f"\n✅ 已生成: {OUTPUT_HTML}")

with open(OUTPUT_JS, 'w', encoding='utf-8') as f:
    f.write(script_js)
print(f"✅ 已生成: {OUTPUT_JS}")

with open(OUTPUT_CSS, 'w', encoding='utf-8') as f:
    f.write(css_content)
print(f"✅ 已生成: {OUTPUT_CSS}")

print(f"\n{'=' * 60}")
print(f"🎉 生成完成！")
print(f"{'=' * 60}")
print(f"\n📁 文件保存在: {OUTPUT_DIR}")
print(f"\n🚀 启动方式:")
print(f"   1. 双击打开 {OUTPUT_HTML}")
print(f"   2. 或者运行: cd {OUTPUT_DIR} && python -m http.server 8080")
print(f"      然后访问: http://localhost:8080")
print(f"\n📊 数据统计:")
print(f"   - 关键词总数: {len(top_50)}")
print(f"   - 平均排名: {round(sum(item['rank'] for item in top_50) / len(top_50))}")
print(f"   - 分类数量: {len(cat_stats)}")