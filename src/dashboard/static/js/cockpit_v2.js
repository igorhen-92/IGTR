/**
 * IGTR COCKPIT V2 - Javascript Controller
 * Architectural Rule: Strict Dumb Renderer (No Frontend Math)
 */

let charts = {};

async function safeFetch(url) {
    try {
        const r = await fetch(url);
        if(!r.ok) throw new Error("HTTP " + r.status);
        return await r.json();
    } catch(e) {
        console.error("Fetch Error:", url, e);
        return null;
    }
}

const fm = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

// =====================================
// PILAR 1: COMMAND CENTER
// =====================================
async function initPilar1() {
    loadOverview();
    loadPipeline();
    loadIntegrity();
    loadExposure();
    loadHeatmap();
    
    // Auto-refresh Headline
    if(!window.pilar1Interval) {
        window.pilar1Interval = setInterval(loadOverview, 10000);
    }
}

async function loadOverview() {
    const data = await safeFetch('/api/v2/command/overview');
    if(!data) return;
    
    const pnlEl = document.getElementById('v1-net-pnl');
    pnlEl.innerText = fm.format(data.net_pnl_global);
    pnlEl.className = `text-3xl font-mono font-bold ${data.net_pnl_global >= 0 ? 'text-emerald-400' : 'text-rose-400'}`;
    
    document.getElementById('v1-trades-fechados').innerText = data.trades_fechados;
    document.getElementById('v1-uptime').innerText = data.uptime_pct + '%';
    
    const card = document.getElementById('v1-uptime-card');
    if(data.uptime_pct < 99) {
        card.classList.add('bg-rose-900/30', 'border-rose-500');
    }
}

async function loadPipeline() {
    const data = await safeFetch('/api/v2/command/pipeline');
    if(!data) return;
    
    if(charts.pipeline) charts.pipeline.destroy();
    
    const options = {
        series: [{
            name: 'Monitorados', data: [data.monitorados]
        }, {
            name: 'Auditoria', data: [data.aguardando_auditoria]
        }, {
            name: 'Wins', data: [data.wins]
        }, {
            name: 'Losses', data: [data.losses]
        }],
        chart: { type: 'bar', height: 200, stacked: true, toolbar: {show: false}, background: 'transparent' },
        plotOptions: { bar: { horizontal: true, borderRadius: 4 } },
        colors: ['#3b82f6', '#eab308', '#10b981', '#f43f5e'],
        xaxis: { categories: ['Pipeline'], labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {show: false} },
        legend: { labels: {colors: '#e5e7eb'} },
        theme: { mode: 'dark' }
    };
    
    charts.pipeline = new ApexCharts(document.querySelector("#chart-pipeline-funnel"), options);
    charts.pipeline.render();
}

async function loadIntegrity() {
    const data = await safeFetch('/api/v2/command/integrity_check');
    if(!data) return;
    
    const mathEl = document.getElementById('v4-math');
    if(data.math_match) {
        mathEl.className = 'text-emerald-400';
        mathEl.innerHTML = '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path></svg>';
    } else {
        mathEl.className = 'text-rose-400 font-bold';
        mathEl.innerText = 'FALHA';
    }
    
    document.getElementById('v4-ghost').innerText = data.ghost_trades_count;
    document.getElementById('v4-orphan').innerText = data.orphan_metrics_count;
}

async function loadExposure() {
    const data = await safeFetch('/api/v2/command/exposure');
    if(!data) return;
    
    // Simulate Gauge via RadialBar
    if(charts.exposure) charts.exposure.destroy();
    
    const pct = (data.long_exposure / (data.long_exposure + data.short_exposure)) * 100;
    
    const options = {
        series: [pct],
        chart: { type: 'radialBar', height: 280, background: 'transparent' },
        plotOptions: {
            radialBar: {
                startAngle: -135, endAngle: 135,
                hollow: { size: '60%' },
                track: { background: '#374151' },
                dataLabels: {
                    name: { show: true, color: '#9ca3af', fontSize: '12px' },
                    value: { show: true, color: '#e5e7eb', fontSize: '20px', formatter: v => fm.format(data.net_exposure) }
                }
            }
        },
        fill: { type: 'gradient', gradient: { shade: 'dark', type: 'horizontal', colorStops: [ {offset: 0, color: '#f43f5e'}, {offset: 100, color: '#10b981'} ] } },
        stroke: { lineCap: 'round' },
        labels: ['Net Exposure'],
        theme: { mode: 'dark' }
    };
    
    charts.exposure = new ApexCharts(document.querySelector("#chart-exposure"), options);
    charts.exposure.render();
}

async function loadHeatmap() {
    const data = await safeFetch('/api/v2/health/heatmap');
    if(!data) return;
    
    const grid = document.getElementById('heatmap-grid');
    grid.innerHTML = '';
    
    for(const [svc, status] of Object.entries(data)) {
        const isOk = status === 'ONLINE';
        const color = isOk ? 'bg-emerald-500/20 border-emerald-500/50 text-emerald-400' : 'bg-rose-500/20 border-rose-500/50 text-rose-400';
        grid.innerHTML += `
            <div class="border rounded p-3 text-center ${color}">
                <div class="text-xs font-bold uppercase mb-1">${svc.replace('_', ' ')}</div>
                <div class="text-xs">${status}</div>
            </div>
        `;
    }
}

// =====================================
// PILAR 2: ASSET MANAGEMENT
// =====================================

async function initPilar2() {
    const pid = document.getElementById('fund-selector').value;
    loadFundPolicy(pid);
    loadEquityCurve(pid);
    loadFundMetrics(pid);
    loadRiskProfile(pid);
    loadCorrelation(pid);
    loadTradeLog(pid);
}

async function loadFundPolicy(pid) {
    const data = await safeFetch(`/api/v2/product/${pid}/policy`);
    if(!data) return;
    
    const c = document.getElementById('fund-policy-cards');
    c.innerHTML = `
        <div class="bg-gray-800/50 p-4 rounded text-center">
            <div class="text-xs text-gray-400 uppercase">Capital Inicial</div>
            <div class="text-lg font-mono text-gray-200">${fm.format(data.capital_inicial)}</div>
        </div>
        <div class="bg-gray-800/50 p-4 rounded text-center">
            <div class="text-xs text-gray-400 uppercase">Teto de Posições</div>
            <div class="text-lg font-mono text-gray-200">${data.teto_posicoes}</div>
        </div>
        <div class="bg-gray-800/50 p-4 rounded text-center">
            <div class="text-xs text-gray-400 uppercase">Política</div>
            <div class="text-sm font-semibold text-blue-400 mt-1">${data.regra_reinvestimento}</div>
        </div>
    `;
}

async function loadEquityCurve(pid) {
    const data = await safeFetch(`/api/v2/product/${pid}/equity_curve`);
    if(!data) return;
    
    if(charts.equity) charts.equity.destroy();
    
    const options = {
        series: [{ name: 'Fund Equity', data: data.equity_curve }],
        chart: { type: 'area', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#3b82f6'],
        fill: { type: 'gradient', gradient: { shadeIntensity: 1, opacityFrom: 0.5, opacityTo: 0.0, stops: [0, 100] } },
        dataLabels: { enabled: false },
        stroke: { curve: 'smooth', width: 2 },
        xaxis: { type: 'datetime', labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {formatter: v => fm.format(v), style: {colors: '#9ca3af'}} },
        annotations: {
            yaxes: [{ y: 15000, borderColor: '#eab308', strokeDashArray: 4, label: { text: 'Capital Inicial Base', style: {color: '#eab308', background: 'transparent'} } }]
        },
        theme: { mode: 'dark' }
    };
    
    charts.equity = new ApexCharts(document.querySelector("#chart-equity"), options);
    charts.equity.render();
}

async function loadFundMetrics(pid) {
    const data = await safeFetch(`/api/v2/product/${pid}/portfolio_metrics`);
    if(!data) return;
    
    const warn = data.margin_usage_pct > 80 ? 'text-rose-400 font-bold' : 'text-gray-300';
    
    document.getElementById('portfolio-metrics-table').innerHTML = `
        <table class="w-full text-left text-sm text-gray-300">
            <tr class="border-b border-gray-700">
                <td class="py-3">PnL Global</td>
                <td class="py-3 text-right font-mono font-bold ${data.pnl_fundo >= 0 ? 'text-emerald-400' : 'text-rose-400'}">${fm.format(data.pnl_fundo)}</td>
            </tr>
            <tr class="border-b border-gray-700">
                <td class="py-3">CAGR Esperado</td>
                <td class="py-3 text-right font-mono text-gray-200">${data.cagr}</td>
            </tr>
            <tr class="border-b border-gray-700">
                <td class="py-3">Max Drawdown</td>
                <td class="py-3 text-right font-mono text-gray-200">${data.max_dd_fundo}</td>
            </tr>
            <tr>
                <td class="py-3">Uso de Margem (%)</td>
                <td class="py-3 text-right font-mono ${warn}">${data.margin_usage_pct}%</td>
            </tr>
        </table>
    `;
}

async function loadRiskProfile(pid) {
    const data = await safeFetch(`/api/v2/product/${pid}/risk_profile`);
    if(!data) return;
    
    document.getElementById('risk-var').innerText = fm.format(data.var_95);
    document.getElementById('risk-shortfall').innerText = fm.format(data.expected_shortfall);
    
    if(charts.sector) charts.sector.destroy();
    
    const options = {
        series: data.concentracao_setorial.map(d => d.pct),
        labels: data.concentracao_setorial.map(d => d.setor),
        chart: { type: 'donut', height: 200, background: 'transparent' },
        theme: { mode: 'dark' },
        stroke: { show: false },
        legend: { position: 'bottom' }
    };
    
    charts.sector = new ApexCharts(document.querySelector("#chart-sector-donut"), options);
    charts.sector.render();
}

async function loadCorrelation(pid) {
    const data = await safeFetch(`/api/v2/product/${pid}/correlation_matrix`);
    if(!data) return;
    
    if(charts.corr) charts.corr.destroy();
    
    const options = {
        series: data.series,
        chart: { type: 'heatmap', height: 260, toolbar: {show: false}, background: 'transparent' },
        dataLabels: { enabled: true, style: { colors: ['#fff'] } },
        colors: ['#008FFB'],
        xaxis: { labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {style: {colors: '#9ca3af'}} },
        theme: { mode: 'dark' }
    };
    
    charts.corr = new ApexCharts(document.querySelector("#chart-correlation"), options);
    charts.corr.render();
}

async function loadTradeLog(pid) {
    const data = await safeFetch(`/api/v2/product/${pid}/trade_log`);
    if(!data) return;
    
    const tbody = document.getElementById('trade-log-body');
    tbody.innerHTML = '';
    
    data.trades.forEach(t => {
        const isRej = t.causalidade.includes('Rejeitado');
        const rColor = isRej ? 'text-gray-600 line-through' : (t.resultado_brl > 0 ? 'text-emerald-400' : 'text-rose-400');
        const cColor = isRej ? 'text-rose-400/70 text-xs' : 'text-gray-400 text-xs';
        
        tbody.innerHTML += `
            <tr class="border-b border-gray-800 hover:bg-gray-800/50 transition-colors">
                <td class="px-4 py-3 font-mono ${isRej ? 'text-gray-600' : 'text-gray-300'}">${t.timestamp}</td>
                <td class="px-4 py-3 font-bold ${isRej ? 'text-gray-600' : 'text-gray-200'}">${t.ativo}</td>
                <td class="px-4 py-3 text-xs ${isRej ? 'text-gray-600' : 'text-blue-400'}">${t.setup}</td>
                <td class="px-4 py-3 text-xs ${isRej ? 'text-gray-600' : 'text-gray-300'}">${t.sizing}</td>
                <td class="px-4 py-3 ${cColor}">${t.causalidade}</td>
                <td class="px-4 py-3 text-right font-mono font-bold ${rColor}">${isRej ? '---' : fm.format(t.resultado_brl)}</td>
            </tr>
        `;
    });
}

// Initial Boot
document.addEventListener('DOMContentLoaded', () => {
    initPilar1();
});
