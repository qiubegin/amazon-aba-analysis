/**
 * 亚马逊ABA关键词趋势分析
 * 基于真实周数据 + 模拟历史趋势
 */

// ========== 基于真实数据的TOP50关键词 ==========
const REAL_KEYWORDS = [
    { rank: 1, keyword: "off campus", trend: "+12%", category: "books", brand: "PIPER", prevRank: 2 },
    { rank: 2, keyword: "lol last one laughing", trend: "+8%", category: "toys", brand: "Ravensburger", prevRank: 3 },
    { rank: 3, keyword: "l", trend: "-2%", category: "toys", brand: "ANTONIO ROSSI", prevRank: 1 },
    { rank: 4, keyword: "lol", trend: "+5%", category: "toys", brand: "L.O.L. Surprise!", prevRank: 6 },
    { rank: 5, keyword: "pool", trend: "+15%", category: "sports", brand: "Bestway", prevRank: 10 },
    { rank: 6, keyword: "ventilator", trend: "+3%", category: "home", brand: "toe electronics", prevRank: 7 },
    { rank: 7, keyword: "klimaanlage", trend: "-5%", category: "electronics", brand: "AERONE", prevRank: 5 },
    { rank: 8, keyword: "fliegengitter fenster", trend: "+20%", category: "home", brand: "EASYmaxx", prevRank: 15 },
    { rank: 9, keyword: "off", trend: "-1%", category: "books", brand: "PIPER", prevRank: 8 },
    { rank: 10, keyword: "sommerkleid damen", trend: "+25%", category: "clothing", brand: "C&A", prevRank: 20 },
    { rank: 11, keyword: "meine bestellungen anzeigen", trend: "0%", category: "electronics", brand: "Amazon", prevRank: 11 },
    { rank: 12, keyword: "from", trend: "+2%", category: "books", brand: "From Mom", prevRank: 14 },
    { rank: 13, keyword: "lo", trend: "-3%", category: "toys", brand: "L.O.L.", prevRank: 10 },
    { rank: 14, keyword: "klimaanlage mobil", trend: "+10%", category: "electronics", brand: "Brandson", prevRank: 18 },
    { rank: 15, keyword: "sandalen damen", trend: "+30%", category: "clothing", brand: "Birkenstock", prevRank: 25 },
    { rank: 16, keyword: "birkenstock damen", trend: "+18%", category: "clothing", brand: "Birkenstock", prevRank: 22 },
    { rank: 17, keyword: "sonnenschirm", trend: "+35%", category: "home", brand: "GardenJoy", prevRank: 30 },
    { rank: 18, keyword: "panini wm 2026 sticker", trend: "+50%", category: "sports", brand: "Panini", prevRank: 40 },
    { rank: 19, keyword: "fliegengitter balkontür", trend: "+15%", category: "home", brand: "EASYmaxx", prevRank: 25 },
    { rank: 20, keyword: "musselin decke", trend: "+8%", category: "home", brand: "Musselin", prevRank: 22 },
    { rank: 21, keyword: "kurze hosen herren", trend: "+28%", category: "clothing", brand: "Jack & Jones", prevRank: 32 },
    { rank: 22, keyword: "sonnenbrille herren", trend: "+12%", category: "clothing", brand: "Ray-Ban", prevRank: 26 },
    { rank: 23, keyword: "bikini damen set", trend: "+40%", category: "clothing", brand: "C&A", prevRank: 38 },
    { rank: 24, keyword: "the boys", trend: "+5%", category: "books", brand: "Dynamite", prevRank: 25 },
    { rank: 25, keyword: "eiswürfelmaschine", trend: "+22%", category: "home", brand: "toe electronics", prevRank: 32 },
    { rank: 26, keyword: "badehose herren", trend: "+18%", category: "clothing", brand: "Speedo", prevRank: 30 },
    { rank: 27, keyword: "planschbecken", trend: "+45%", category: "sports", brand: "Bestway", prevRank: 42 },
    { rank: 28, keyword: "dutton ranch", trend: "+8%", category: "books", brand: "Random House", prevRank: 30 },
    { rank: 29, keyword: "sonnensegel", trend: "+25%", category: "home", brand: "GardenJoy", prevRank: 38 },
    { rank: 30, keyword: "kurze hose damen", trend: "+22%", category: "clothing", brand: "Zara", prevRank: 38 },
    { rank: 31, keyword: "t shirt herren", trend: "+10%", category: "clothing", brand: "H&M", prevRank: 34 },
    { rank: 32, keyword: "spiderman", trend: "+5%", category: "toys", brand: "Marvel", prevRank: 33 },
    { rank: 33, keyword: "iphone 17", trend: "-8%", category: "electronics", brand: "Apple", prevRank: 30 },
    { rank: 34, keyword: "badeanzug damen", trend: "+15%", category: "clothing", brand: "C&A", prevRank: 40 },
    { rank: 35, keyword: "euphoria", trend: "+3%", category: "books", brand: "HBO", prevRank: 36 },
    { rank: 36, keyword: "mobile klimaanlage", trend: "+12%", category: "electronics", brand: "Brandson", prevRank: 42 },
    { rank: 37, keyword: "wasserpistole", trend: "+55%", category: "toys", brand: "Hasbro", prevRank: 55 },
    { rank: 38, keyword: "ventilator leise", trend: "+8%", category: "home", brand: "toe electronics", prevRank: 42 },
    { rank: 39, keyword: "klimaanlage ohne abluftschlauch", trend: "+15%", category: "electronics", brand: "AERONE", prevRank: 45 },
    { rank: 40, keyword: "sandalen mädchen", trend: "+20%", category: "clothing", brand: "Birkenstock", prevRank: 48 },
    { rank: 41, keyword: "bikini", trend: "+35%", category: "clothing", brand: "C&A", prevRank: 52 },
    { rank: 42, keyword: "kindle", trend: "-2%", category: "electronics", brand: "Amazon", prevRank: 41 },
    { rank: 43, keyword: "fitbit air", trend: "+5%", category: "electronics", brand: "Fitbit", prevRank: 45 },
    { rank: 44, keyword: "power bank", trend: "+3%", category: "electronics", brand: "Anker", prevRank: 45 },
    { rank: 45, keyword: "planschbecken für kinder", trend: "+50%", category: "sports", brand: "Intex", prevRank: 60 },
    { rank: 46, keyword: "sonnenbrille damen", trend: "+15%", category: "clothing", brand: "Ray-Ban", prevRank: 52 },
    { rank: 47, keyword: "kühlmatte hund", trend: "+30%", category: "home", brand: "PetFusion", prevRank: 58 },
    { rank: 48, keyword: "spider noir", trend: "+8%", category: "toys", brand: "Marvel", prevRank: 50 },
    { rank: 49, keyword: "more nutrition", trend: "+12%", category: "sports", brand: "More Nutrition", prevRank: 54 },
    { rank: 50, keyword: "pokemon karten", trend: "+25%", category: "toys", brand: "Pokémon", prevRank: 62 }
];

// ========== 生成52周模拟数据 ==========
function generateWeeklyData(year) {
    const weeks = Array.from({ length: 52 }, (_, i) => i + 1);
    let baseValue;

    if (year === 2024) {
        // 2024年：排名较高，整体下降趋势
        baseValue = weeks.map((_, i) => {
            let rank = 120 - i * 0.5 + Math.sin(i * 0.3) * 15 + (Math.random() - 0.5) * 8;
            return Math.max(1, Math.min(300, Math.round(rank)));
        });
    } else if (year === 2025) {
        // 2025年：中等排名，波动较大
        baseValue = weeks.map((_, i) => {
            let rank = 90 - i * 0.3 + Math.sin(i * 0.5) * 20 + Math.cos(i * 0.2) * 10 + (Math.random() - 0.5) * 10;
            return Math.max(1, Math.min(300, Math.round(rank)));
        });
    } else {
        // 2026年：基于真实数据，排名持续改善
        baseValue = weeks.map((_, i) => {
            let rank = 65 - i * 0.6 + Math.sin(i * 0.4) * 12 + (Math.random() - 0.5) * 6;
            return Math.max(1, Math.min(200, Math.round(rank)));
        });
    }

    // 确保第22周（当前周）匹配真实数据的平均排名
    const currentAvgRank = 25.5;
    if (year === 2026) {
        baseValue[21] = currentAvgRank;
        // 平滑周边数据
        for (let i = 18; i <= 24; i++) {
            if (i !== 21) {
                baseValue[i] = Math.round(baseValue[i] * 0.7 + currentAvgRank * 0.3);
            }
        }
    }

    return {
        year: year,
        weekly_ranks: baseValue,
        avg_rank: Math.round(baseValue.reduce((a, b) => a + b, 0) / 52),
        best_rank: Math.min(...baseValue),
        worst_rank: Math.max(...baseValue),
        total_keywords: REAL_KEYWORDS.length
    };
}

// 生成三年数据
const YEARLY_DATA = {
    2024: generateWeeklyData(2024),
    2025: generateWeeklyData(2025),
    2026: generateWeeklyData(2026)
};

// 分类名称映射
const CATEGORY_NAMES = {
    'clothing': '👕 服装服饰',
    'electronics': '📱 电子产品',
    'home': '🏠 家居用品',
    'sports': '🏃 运动户外',
    'beauty': '💄 美妆个护',
    'toys': '🎮 玩具游戏',
    'books': '📚 图书音像',
    'auto': '🚗 汽车用品',
    'baby': '👶 母婴用品'
};

const CATEGORY_ICONS = {
    'clothing': '👕',
    'electronics': '📱',
    'home': '🏠',
    'sports': '🏃',
    'beauty': '💄',
    'toys': '🎮',
    'books': '📚',
    'auto': '🚗',
    'baby': '👶'
};

// ========== 全局变量 ==========
let currentYear = '2026';
let currentCategory = 'all';
let currentChart = null;
let currentZoom = { start: 0, end: 100 };
let filteredKeywords = [...REAL_KEYWORDS];

// 52周标签
const weeks = Array.from({ length: 52 }, (_, i) => `W${i + 1}`);

// ========== 初始化 ==========
function init() {
    updateCategoryCounts();
    setupEventListeners();
    updateKPI(currentYear);
    updateTable();
    renderChart();
}

function updateCategoryCounts() {
    const counts = {};
    REAL_KEYWORDS.forEach(kw => {
        counts[kw.category] = (counts[kw.category] || 0) + 1;
    });

    document.querySelectorAll('.cat-btn').forEach(btn => {
        const cat = btn.dataset.cat;
        if (cat === 'all') {
            btn.innerHTML = `📌 全部 (${REAL_KEYWORDS.length})`;
        } else if (counts[cat]) {
            btn.innerHTML = `${CATEGORY_ICONS[cat] || '📌'} ${CATEGORY_NAMES[cat] || cat} (${counts[cat]})`;
        }
    });
}

function setupEventListeners() {
    // 年份切换
    document.querySelectorAll('.year-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.year-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentYear = btn.dataset.year;

            if (currentYear === 'compare') {
                renderComparisonChart();
                document.getElementById('chartTitle').textContent = '关键词排名趋势 - 2024/2025/2026 三年对比';
            } else {
                updateKPI(currentYear);
                renderChart();
                document.getElementById('chartTitle').textContent = `关键词排名趋势 - ${currentYear}年`;
            }
        });
    });

    // 分类筛选
    document.querySelectorAll('.cat-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.cat-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentCategory = btn.dataset.cat;
            updateTable();
        });
    });

    // 图表缩放
    document.getElementById('zoomInBtn')?.addEventListener('click', () => zoomChart('in'));
    document.getElementById('zoomOutBtn')?.addEventListener('click', () => zoomChart('out'));
    document.getElementById('resetZoomBtn')?.addEventListener('click', () => zoomChart('reset'));

    // 窗口缩放
    window.addEventListener('resize', () => {
        if (currentChart) currentChart.resize();
    });

    // 更新时间
    document.getElementById('updateTime').textContent = new Date().toLocaleDateString();
}

function updateKPI(year) {
    const data = YEARLY_DATA[year];
    if (!data) return;

    const weeklyRanks = data.weekly_ranks;
    const currentRank = weeklyRanks[weeklyRanks.length - 1];
    const firstRank = weeklyRanks[0];
    const changePercent = ((currentRank - firstRank) / firstRank * 100).toFixed(1);
    const isImproving = currentRank < firstRank;

    document.getElementById('currentRank').innerHTML = `${currentRank}<span class="kpi-unit">位</span>`;
    document.getElementById('avgRank').innerHTML = `${data.avg_rank}<span class="kpi-unit">位</span>`;
    document.getElementById('bestRank').innerHTML = `${data.best_rank}<span class="kpi-unit">位</span>`;
    document.getElementById('totalKeywords').innerHTML = `${data.total_keywords.toLocaleString()}<span class="kpi-unit">个</span>`;

    const trendEl = document.getElementById('rankTrend');
    trendEl.innerHTML = isImproving ? `📈 年度改善 ${Math.abs(changePercent)}%` : `📉 年度恶化 ${Math.abs(changePercent)}%`;
    trendEl.className = `kpi-trend ${isImproving ? 'trend-up' : 'trend-down'}`;
}

function updateTable() {
    let filtered = [...REAL_KEYWORDS];

    if (currentCategory !== 'all') {
        filtered = filtered.filter(k => k.category === currentCategory);
    }

    const tableBody = document.getElementById('tableBody');

    if (filtered.length === 0) {
        tableBody.innerHTML = '<div class="loading">暂无数据</div>';
        return;
    }

    tableBody.innerHTML = filtered.slice(0, 50).map((item, idx) => {
        const trendValue = parseFloat(item.trend);
        const isUp = trendValue > 0;
        const trendClass = isUp ? 'trend-up' : 'trend-down';
        const trendSymbol = isUp ? '↑' : '↓';

        return `
            <div class="table-row">
                <div class="rank-col">${idx + 1}</div>
                <div class="keyword-col" title="${item.keyword}">${item.keyword}</div>
                <div class="text-right ${trendClass}">${trendSymbol} ${item.trend}</div>
                <div class="text-right">${CATEGORY_ICONS[item.category] || '📌'} ${CATEGORY_NAMES[item.category] || item.category}</div>
                <div class="text-right">🏷️ ${item.brand}</div>
            </div>
        `;
    }).join('');
}

function renderChart() {
    if (!currentChart) {
        currentChart = echarts.init(document.getElementById('trendChart'));
    }

    const yearData = YEARLY_DATA[currentYear];
    if (!yearData) return;

    const option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' },
            formatter: function(params) {
                return `<strong>${params[0].axisValue}</strong><br/>排名: ${Math.round(params[0].value)}位`;
            }
        },
        grid: {
            left: '8%',
            right: '8%',
            bottom: '12%',
            top: '8%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: weeks,
            name: '周次 (Week)',
            nameLocation: 'middle',
            nameGap: 40,
            axisLabel: {
                rotate: 45,
                interval: 5,
                fontSize: 10,
                color: '#64748b'
            },
            axisLine: { lineStyle: { color: '#e2e8f0' } }
        },
        yAxis: {
            type: 'value',
            name: '排名位置 (数值越小越靠前)',
            inverse: true,
            nameTextStyle: { color: '#94a3b8', fontSize: 11 },
            axisLabel: { color: '#475569' },
            splitLine: { lineStyle: { color: '#f1f5f9', type: 'dashed' } }
        },
        dataZoom: [
            { type: 'slider', show: true, xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end, bottom: 5 },
            { type: 'inside', xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end }
        ],
        series: [{
            type: 'line',
            data: yearData.weekly_ranks,
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            lineStyle: { width: 2.5, color: '#ff9900' },
            areaStyle: {
                opacity: 0.15,
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#ff9900' },
                    { offset: 1, color: '#ff6600' }
                ])
            },
            itemStyle: { color: '#ff6600' },
            label: {
                show: true,
                position: 'top',
                formatter: (params) => params.value <= 30 ? params.value : '',
                fontSize: 10,
                color: '#ff6600'
            }
        }]
    };

    currentChart.setOption(option, true);
}

function renderComparisonChart() {
    if (!currentChart) {
        currentChart = echarts.init(document.getElementById('trendChart'));
    }

    const option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' },
            formatter: function(params) {
                let result = `<strong>${params[0].axisValue}</strong><br/>`;
                params.forEach(p => {
                    result += `${p.marker} ${p.seriesName}: ${Math.round(p.value)}位<br/>`;
                });
                return result;
            }
        },
        legend: {
            data: ['2024年', '2025年', '2026年'],
            top: 0,
            right: 10,
            icon: 'circle',
            textStyle: { color: '#475569' }
        },
        grid: {
            left: '8%',
            right: '8%',
            bottom: '12%',
            top: '12%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: weeks,
            name: '周次 (Week)',
            nameLocation: 'middle',
            nameGap: 40,
            axisLabel: {
                rotate: 45,
                interval: 5,
                fontSize: 10,
                color: '#64748b'
            }
        },
        yAxis: {
            type: 'value',
            name: '排名位置',
            inverse: true,
            nameTextStyle: { color: '#94a3b8', fontSize: 11 },
            axisLabel: { color: '#475569' }
        },
        dataZoom: [
            { type: 'slider', show: true, xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end, bottom: 5 },
            { type: 'inside', xAxisIndex: [0], start: currentZoom.start, end: currentZoom.end }
        ],
        series: [
            {
                name: '2024年',
                type: 'line',
                data: YEARLY_DATA['2024'].weekly_ranks,
                smooth: true,
                symbol: 'circle',
                symbolSize: 5,
                lineStyle: { width: 2, color: '#94a3b8' },
                areaStyle: { opacity: 0.08, color: '#94a3b8' }
            },
            {
                name: '2025年',
                type: 'line',
                data: YEARLY_DATA['2025'].weekly_ranks,
                smooth: true,
                symbol: 'diamond',
                symbolSize: 5,
                lineStyle: { width: 2, color: '#64748b' },
                areaStyle: { opacity: 0.08, color: '#64748b' }
            },
            {
                name: '2026年',
                type: 'line',
                data: YEARLY_DATA['2026'].weekly_ranks,
                smooth: true,
                symbol: 'triangle',
                symbolSize: 6,
                lineStyle: { width: 2.5, color: '#ff9900' },
                areaStyle: { opacity: 0.15, color: '#ff9900' }
            }
        ]
    };

    currentChart.setOption(option, true);
}

function zoomChart(action) {
    if (action === 'in') {
        currentZoom.start = Math.min(currentZoom.start + 10, 90);
        currentZoom.end = Math.max(currentZoom.end - 10, 10);
    } else if (action === 'out') {
        currentZoom.start = Math.max(currentZoom.start - 10, 0);
        currentZoom.end = Math.min(currentZoom.end + 10, 100);
    } else if (action === 'reset') {
        currentZoom = { start: 0, end: 100 };
    }

    if (currentYear === 'compare') {
        renderComparisonChart();
    } else {
        renderChart();
    }
}

// 启动应用
init();