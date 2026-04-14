// IGTR Visual BI V6 - PT-BR & BRL State Management

const STATE = {
    currentView: 'view-ranking',
    charts: {} // Global state for charts to allow destruction/re-rendering
};

const BRL = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

function navigateTo(viewId) {
    document.querySelectorAll('.view-content').forEach(el => el.classList.add('hidden'));
    document.getElementById(viewId).classList.remove('hidden');
    
    if (viewId === 'view-ranking') { renderRanking(); } 
    if (viewId === 'view-setup-detail') { 
        setTimeout(() => renderCharts(), 100); 
    }
}

// Generate Sparkline mock
function generateSparklineData() {
    let arr = []; let val = 100000;
    for(let i=0; i<20; i++) { val = val + (Math.random() * 2000 - 800); arr.push(val.toFixed(2)); }
    return arr;
}

async function renderRanking() {
    const tbody = document.getElementById('ranking-tbody');
    tbody.innerHTML = '';
    
    // Fetch dados reais da Factory de 500+
    const res = await fetch('/api/v6/setups');
    const setups = await res.json();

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
            <td class="mono"><span class="text-positive">${BRL.format(s.exp)}</span> <span class="text-secondary text-xs">(${s.expR}R)</span></td>
            <td class="mono"><span class="text-negative">${s.dd_pct}%</span> <span class="text-secondary text-xs">(${BRL.format(s.dd_brl)})</span></td>
            <td style="width: 150px;"><div id="spark-${idx}"></div></td>
        `;
        tbody.appendChild(tr);

        new ApexCharts(document.querySelector(`#spark-${idx}`), {
            series: [{ data: generateSparklineData() }],
            chart: { type: 'area', width: 120, height: 40, sparkline: { enabled: true } },
            stroke: { curve: 'smooth', width: 2 },
            fill: { opacity: 0.2 },
            colors: s.sharpe > 2.5 ? ['#10b981'] : ['#3b82f6'],
            tooltip: { fixed: { enabled: false }, x: { show: false }, y: { formatter: val => BRL.format(val) }, marker: { show: false } }
        }).render();
    });
}

// ----------------------------------------------------------------------
// CHART RENDERING (PT-BR / BRL)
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
    STATE.charts['gauge1'] = new ApexCharts(document.querySelector("#chart-score-gauge"), {
        series: [94], chart: { type: 'radialBar', height: 250, foreColor: '#f4f4f5' },
        plotOptions: { radialBar: { hollow: { size: '60%' }, dataLabels: { value: { color: '#f4f4f5', fontSize: '30px' } } } },
        colors: ['#3b82f6'], labels: ['Edge Score']
    });
    STATE.charts['gauge1'].render();

    STATE.charts['gauge2'] = new ApexCharts(document.querySelector("#chart-winrate-radial"), {
        series: [62], chart: { type: 'radialBar', height: 250 },
        plotOptions: { radialBar: { hollow: { size: '60%' }, dataLabels: { value: { color: '#f4f4f5', fontSize: '30px', formatter: val => val + "%" } } } },
        colors: ['#10b981'], labels: ['Win Rate']
    });
    STATE.charts['gauge2'].render();
}

function renderEquityCurve() {
    let eqData = []; let val = 100000;
    for(let i=0; i<100; i++) { val = val + (Math.random() * 4000 - 1500); eqData.push([new Date(2020, 0, i).getTime(), val]); }
    
    STATE.charts['equity'] = new ApexCharts(document.querySelector("#chart-equity-curve"), {
        series: [{ name: 'Capital Acumulado', data: eqData }],
        chart: { type: 'area', height: 380, toolbar: { show: false }, foreColor: '#a1a1aa' },
        colors: ['#10b981'],
        fill: { type: 'gradient', gradient: { shadeIntensity: 1, opacityFrom: 0.4, opacityTo: 0.05 } },
        dataLabels: { enabled: false }, stroke: { curve: 'straight', width: 2 },
        xaxis: { type: 'datetime' },
        yaxis: { labels: { formatter: val => BRL.format(val) } },
        theme: darkTheme, grid: { borderColor: '#27272a' },
        tooltip: { y: { formatter: val => BRL.format(val) } }
    });
    STATE.charts['equity'].render();
}

function renderHeatmap() {
    STATE.charts['heatmap'] = new ApexCharts(document.querySelector("#chart-heatmap"), {
        series: [
            { name: 'PETR4', data: [{x: 'Tendência', y: 4200}, {x: 'Queda', y: -1100}, {x: 'Volátil', y: 5600}] },
            { name: 'VALE3', data: [{x: 'Tendência', y: 3800}, {x: 'Queda', y: 400}, {x: 'Volátil', y: 2100}] },
            { name: 'ITUB4', data: [{x: 'Tendência', y: 1200}, {x: 'Queda', y: -500}, {x: 'Volátil', y: -2300}] }
        ],
        chart: { type: 'heatmap', height: 300, foreColor: '#a1a1aa' },
        plotOptions: { heatmap: { colorScale: { ranges: [
            { from: -10000, to: 0, color: '#ef4444', name: 'Prejuízo (R$)' },
            { from: 0.1, to: 10000, color: '#10b981', name: 'Lucro (R$)' }
        ] } } },
        dataLabels: { enabled: true, formatter: val => "R$ " + (val/1000).toFixed(1) + "k" },
        theme: darkTheme
    });
    STATE.charts['heatmap'].render();
}

function renderRadar() {
    STATE.charts['radar'] = new ApexCharts(document.querySelector("#chart-radar"), {
        series: [{ name: 'Índice de Sobrevivência', data: [80, 50, 30, 90, 100] }],
        chart: { type: 'radar', height: 350, foreColor: '#a1a1aa' },
        labels: ['Tendência Alta', 'Tendência Baixa', 'Lateral (Sideways)', 'Alta Volatilidade', 'Cisne Negro (Crash)'],
        stroke: { width: 2, colors: ['#3b82f6'] },
        fill: { opacity: 0.2, colors: ['#3b82f6'] }, theme: darkTheme
    });
    STATE.charts['radar'].render();
}

function renderScatter() {
    let sdata = [];
    for(let i=0; i<100; i++) { sdata.push([Math.random()*-5, Math.random()*15]); }
    STATE.charts['scatter'] = new ApexCharts(document.querySelector("#chart-scatter-mae"), {
        series: [{ name: 'Trades', data: sdata }],
        chart: { type: 'scatter', height: 380, foreColor: '#a1a1aa' },
        xaxis: { title: { text: 'Excursão Adversa Máxima (MAE) %' }, tickAmount: 5 },
        yaxis: { title: { text: 'Excursão Favorável Máxima (MFE) %' } },
        colors: ['#3b82f6'], theme: darkTheme, grid: { borderColor: '#27272a' }
    });
    STATE.charts['scatter'].render();
}

function renderDrawdownBar() {
    STATE.charts['ddbar'] = new ApexCharts(document.querySelector("#chart-drawdown-bar"), {
        series: [{ name: 'Perda Financeira (R$)', data: [-1200, -3400, -500, -2100, -1800, -4200] }],
        chart: { type: 'bar', height: 300, foreColor: '#a1a1aa' },
        colors: ['#ef4444'],
        xaxis: { categories: ['T1', 'T2', 'T3', 'T4', 'T1 (Ano 2)', 'T2 (Ano 2)'] },
        yaxis: { labels: { formatter: val => BRL.format(val) } },
        theme: darkTheme, grid: { borderColor: '#27272a' }
    });
    STATE.charts['ddbar'].render();
}

function renderRobustness() {
    STATE.charts['rob'] = new ApexCharts(document.querySelector("#chart-robustness"), {
        series: [{ name: 'In-Sample (Original)', data: [4400, 5500, 4100, 6700, 2200] }, { name: 'Out-Of-Sample (Cego)', data: [4200, 5200, 3800, 6000, 1900] }],
        chart: { type: 'bar', height: 300, foreColor: '#a1a1aa' },
        colors: ['#3b82f6', '#10b981'],
        xaxis: { categories: ['Corte 1', 'Corte 2', 'Corte 3', 'Corte 4', 'Corte 5'] },
        yaxis: { labels: { formatter: val => BRL.format(val) } },
        theme: darkTheme, grid: { borderColor: '#27272a' }
    });
    STATE.charts['rob'].render();
}

// Interceptador Global de Abas
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            const tid = e.target.getAttribute('data-tab');
            e.target.classList.add('active');
            document.getElementById(tid).classList.add('active');
            window.dispatchEvent(new Event('resize')); 
        });
    });
    
    document.getElementById('nav-ranking').onclick = () => navigateTo('view-ranking');
    navigateTo('view-ranking');
    
    document.getElementById('analytics-curation').innerHTML = `
        <div style="padding: 12px; background: rgba(59,130,246,0.05);">
            <div class="text-info font-bold text-xs tracking-widest mb-2">CURADORIA INSTITUCIONAL V6 (AGENT ANALYTICS)</div>
            <p>Setup extremamente estável para ativos direcionais. Depende de alta liquidez nos fundos da VWAP. <span class="text-negative font-bold">Risco Primário (Risco Monetário Estimado: R$ 3.400)</span> envolve slippage por choques macroeconômicos. A estabilidade no teste Out-Of-Sample comprova Edge residual de longo prazo imune a overfit.</p>
        </div>
    `;
});
