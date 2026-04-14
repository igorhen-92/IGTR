// IGTR Visual BI JavaScript logic with ApexCharts

const STATE = {
    currentView: 'view-ranking',
    charts: {} // Store chart instances to destroy/update them
};

function navigateTo(viewId) {
    document.querySelectorAll('.view-content').forEach(el => el.classList.add('hidden'));
    document.getElementById(viewId).classList.remove('hidden');
    
    if (viewId === 'view-ranking') { renderRanking(); } 
    if (viewId === 'view-setup-detail') { 
        setTimeout(() => renderCharts(), 100); 
    }
}

// Generate Mock Data for Ranking Sparklines
function generateSparklineData() {
    let arr = [];
    let val = 100;
    for(let i=0; i<20; i++) { val = val + (Math.random() * 10 - 4); arr.push(val.toFixed(2)); }
    return arr;
}

async function renderRanking() {
    const tbody = document.getElementById('ranking-tbody');
    tbody.innerHTML = '';
    
    const setups = [
        { id: "STP-VWAP-01", name: "Institutional VWAP Rejection", sharpe: 2.85, expectancy: 1.2, dd: -3.4 },
        { id: "STP-REV-04", name: "Volatility Exhaustion Base", sharpe: 2.15, expectancy: 0.85, dd: -6.2 }
    ];

    setups.forEach((s, idx) => {
        const tr = document.createElement('tr');
        tr.onclick = () => {
            document.getElementById('detail-title').innerText = `${s.id}: ${s.name}`;
            navigateTo('view-setup-detail');
        };
        
        tr.innerHTML = `
            <td class="font-bold text-info">${s.id}</td>
            <td>${s.name}</td>
            <td class="mono font-bold text-positive">${s.sharpe}</td>
            <td class="mono">${s.expectancy}</td>
            <td class="mono text-negative">${s.dd}%</td>
            <td style="width: 150px;"><div id="spark-${idx}"></div></td>
        `;
        tbody.appendChild(tr);

        // Render Sparkline in Table
        new ApexCharts(document.querySelector(`#spark-${idx}`), {
            series: [{ data: generateSparklineData() }],
            chart: { type: 'area', width: 120, height: 40, sparkline: { enabled: true } },
            stroke: { curve: 'smooth', width: 2 },
            fill: { opacity: 0.2 },
            colors: s.sharpe > 2.5 ? ['#10b981'] : ['#3b82f6']
        }).render();
    });
}

// ----------------------------------------------------------------------
// COMPLEX CHART RENDERING ENGINE
// ----------------------------------------------------------------------
const darkTheme = { mode: 'dark', palette: 'palette1' };

function destroyCharts() {
    Object.values(STATE.charts).forEach(c => c.destroy());
    STATE.charts = {};
}

function renderCharts() {
    destroyCharts();
    renderGauges();
    renderEquityCurve();
    renderHeatmap();
    renderRadar();
    renderScatter();
    renderDrawdownBar();
    renderRobustness();
}

function renderGauges() {
    const scoreOpts = {
        series: [94],
        chart: { type: 'radialBar', height: 250, foreColor: '#f4f4f5' },
        plotOptions: { radialBar: { hollow: { size: '60%' }, dataLabels: { value: { color: '#f4f4f5', fontSize: '30px' } } } },
        colors: ['#3b82f6'], labels: ['Edge Score']
    };
    STATE.charts['gauge1'] = new ApexCharts(document.querySelector("#chart-score-gauge"), scoreOpts);
    STATE.charts['gauge1'].render();

    const winOpts = {
        series: [62],
        chart: { type: 'radialBar', height: 250 },
        plotOptions: { radialBar: { hollow: { size: '60%' }, dataLabels: { value: { color: '#f4f4f5', fontSize: '30px', formatter: val => val + "%" } } } },
        colors: ['#10b981'], labels: ['Win Rate']
    };
    STATE.charts['gauge2'] = new ApexCharts(document.querySelector("#chart-winrate-radial"), winOpts);
    STATE.charts['gauge2'].render();
}

function renderEquityCurve() {
    let eqData = []; let val = 10000;
    for(let i=0; i<100; i++) { val = val + (Math.random() * 500 - 200); eqData.push([new Date(2020, 0, i).getTime(), val]); }
    
    const opts = {
        series: [{ name: 'Cumulative PnL', data: eqData }],
        chart: { type: 'area', height: 380, toolbar: { show: false }, foreColor: '#a1a1aa' },
        colors: ['#10b981'],
        fill: { type: 'gradient', gradient: { shadeIntensity: 1, opacityFrom: 0.4, opacityTo: 0.05 } },
        dataLabels: { enabled: false },
        stroke: { curve: 'straight', width: 2 },
        xaxis: { type: 'datetime' },
        yaxis: { labels: { formatter: val => "$" + val.toFixed(0) } },
        theme: darkTheme,
        grid: { borderColor: '#27272a' }
    };
    STATE.charts['equity'] = new ApexCharts(document.querySelector("#chart-equity-curve"), opts);
    STATE.charts['equity'].render();
}

function renderHeatmap() {
    const opts = {
        series: [
            { name: 'PETR4', data: [{x: 'Bull', y: 4.2}, {x: 'Bear', y: -1.1}, {x: 'Volatile', y: 5.6}] },
            { name: 'VALE3', data: [{x: 'Bull', y: 3.8}, {x: 'Bear', y: 0.4}, {x: 'Volatile', y: 2.1}] },
            { name: 'ITUB4', data: [{x: 'Bull', y: 1.2}, {x: 'Bear', y: -0.5}, {x: 'Volatile', y: -2.3}] }
        ],
        chart: { type: 'heatmap', height: 300, foreColor: '#a1a1aa' },
        plotOptions: { heatmap: { colorScale: { ranges: [
            { from: -10, to: 0, color: '#ef4444', name: 'Negative' },
            { from: 0.1, to: 10, color: '#10b981', name: 'Positive' }
        ] } } },
        theme: darkTheme
    };
    STATE.charts['heatmap'] = new ApexCharts(document.querySelector("#chart-heatmap"), opts);
    STATE.charts['heatmap'].render();
}

function renderRadar() {
    const opts = {
        series: [{ name: 'Strategy Alpha', data: [80, 50, 30, 90, 100] }],
        chart: { type: 'radar', height: 350, foreColor: '#a1a1aa' },
        labels: ['Bull Trend', 'Bear Trend', 'Sideways', 'High Vol.', 'Black Swan'],
        stroke: { width: 2, colors: ['#3b82f6'] },
        fill: { opacity: 0.2, colors: ['#3b82f6'] },
        theme: darkTheme
    };
    STATE.charts['radar'] = new ApexCharts(document.querySelector("#chart-radar"), opts);
    STATE.charts['radar'].render();
}

function renderScatter() {
    let sdata = [];
    for(let i=0; i<100; i++) { sdata.push([Math.random()*-5, Math.random()*15]); }
    const opts = {
        series: [{ name: 'Trades', data: sdata }],
        chart: { type: 'scatter', height: 380, foreColor: '#a1a1aa' },
        xaxis: { title: { text: 'MAE (%)' }, tickAmount: 5 },
        yaxis: { title: { text: 'MFE (%)' } },
        colors: ['#3b82f6'],
        theme: darkTheme, grid: { borderColor: '#27272a' }
    };
    STATE.charts['scatter'] = new ApexCharts(document.querySelector("#chart-scatter-mae"), opts);
    STATE.charts['scatter'].render();
}

function renderDrawdownBar() {
    const opts = {
        series: [{ name: 'Drawdown Depth', data: [-1.2, -3.4, -0.5, -2.1, -1.8, -4.2] }],
        chart: { type: 'bar', height: 300, foreColor: '#a1a1aa' },
        colors: ['#ef4444'],
        xaxis: { categories: ['Q1', 'Q2', 'Q3', 'Q4', 'Q1_2', 'Q2_2'] },
        theme: darkTheme, grid: { borderColor: '#27272a' }
    };
    STATE.charts['ddbar'] = new ApexCharts(document.querySelector("#chart-drawdown-bar"), opts);
    STATE.charts['ddbar'].render();
}

function renderRobustness() {
    const opts = {
        series: [{ name: 'In-Sample', data: [44, 55, 41, 67, 22] }, { name: 'Out-Of-Sample', data: [42, 52, 38, 60, 19] }],
        chart: { type: 'bar', height: 300, foreColor: '#a1a1aa' },
        colors: ['#3b82f6', '#10b981'],
        xaxis: { categories: ['Metric 1', 'Metric 2', 'Metric 3', 'Metric 4', 'Metric 5'] },
        theme: darkTheme, grid: { borderColor: '#27272a' }
    };
    STATE.charts['rob'] = new ApexCharts(document.querySelector("#chart-robustness"), opts);
    STATE.charts['rob'].render();
}


// Tab Interceptor to fix rendering issues
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            const tid = e.target.getAttribute('data-tab');
            e.target.classList.add('active');
            document.getElementById(tid).classList.add('active');
            
            // Re-render chart if it got stuck due to unrendered width
            window.dispatchEvent(new Event('resize')); 
        });
    });
    
    // Auto start
    document.getElementById('nav-ranking').onclick = () => navigateTo('view-ranking');
    navigateTo('view-ranking');
    
    // Demo text
    document.getElementById('analytics-curation').innerHTML = `
        <div style="padding: 12px; background: rgba(59,130,246,0.05);">
            <div class="text-info font-bold text-xs tracking-widest mb-2">AGENT ANALYTICS CURATION</div>
            <p>Extremely stable setup for trending assets. Relies on deep liquidity pools near daily VWAP. Primary risk involves abrupt macro news shocks (slippage). The 10-Yr Monte Carlo confirms edge persistence.</p>
        </div>
    `;
});
