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
        const isRej = t.Motivo / Causalidade.includes('Rejeitado');
        const rColor = isRej ? 'text-gray-600 line-through' : (t.resultado_brl > 0 ? 'text-emerald-400' : 'text-rose-400');
        const cColor = isRej ? 'text-rose-400/70 text-xs' : 'text-gray-400 text-xs';
        
        tbody.innerHTML += `
            <tr class="border-b border-gray-800 hover:bg-gray-800/50 transition-colors">
                <td class="px-4 py-3 font-mono ${isRej ? 'text-gray-600' : 'text-gray-300'}">${t.timestamp}</td>
                <td class="px-4 py-3 font-bold ${isRej ? 'text-gray-600' : 'text-gray-200'}">${t.ativo}</td>
                <td class="px-4 py-3 text-xs ${isRej ? 'text-gray-600' : 'text-blue-400'}">${t.setup}</td>
                <td class="px-4 py-3 text-xs ${isRej ? 'text-gray-600' : 'text-gray-300'}">${t.sizing}</td>
                <td class="px-4 py-3 ${cColor}">${t.Motivo / Causalidade}</td>
                <td class="px-4 py-3 text-right font-mono font-bold ${rColor}">${isRej ? '---' : fm.format(t.resultado_brl)}</td>
            </tr>
        `;
    });
}

// Initial Boot
document.addEventListener('DOMContentLoaded', () => {
    initPilar1();
});


// =====================================
// PILAR 3: SETUP GOVERNANCE
// =====================================
async function initPilar3() {
    loadSetupCatalog();
    loadUnderwater();
    loadMfeMae();
    loadMonteCarlo();
}

async function loadSetupCatalog() {
    const data = await safeFetch('/api/v2/setups/catalog');
    if(!data) return;
    const tbody = document.getElementById('catalog-body');
    if(!data || data.length === 0) { tbody.innerHTML = '<tr><td colspan="5" class="text-center p-4 text-gray-500">Nenhum setup promovido encontrado</td></tr>'; return; }
    tbody.innerHTML = '';
    data.forEach(t => {
        const pnlColor = t.pnl >= 0 ? 'text-emerald-400' : 'text-rose-400';
        tbody.innerHTML += `
            <tr class="border-b border-gray-800 hover:bg-gray-800/50 transition-colors cursor-pointer" onclick="openDrillDown('${t.id}')">
                <td class="px-4 py-3 font-mono text-blue-400">${t.id}</td>
                <td class="px-4 py-3 text-xs text-gray-400">${t.type} | ${t.market}</td>
                <td class="px-4 py-3 text-xs font-bold text-emerald-400">${t.status}</td>
                <td class="px-4 py-3 text-gray-300">${(t.winrate).toFixed(2)}%</td>
                <td class="px-4 py-3 font-mono text-gray-400">${t.sharpe.toFixed(2)}</td>
                <td class="px-4 py-3 font-mono text-rose-400">${t.max_dd.toFixed(2)}%</td>
                <td class="px-4 py-3 text-right font-mono font-bold ${pnlColor}">${fm.format(t.pnl)}</td>
            </tr>
        `;
    });
}

async function loadUnderwater() {
    const data = await safeFetch('/api/v2/setups/TEST_ID/underwater_curve');
    if(!data || !data.curve || data.curve.length === 0) {
        document.querySelector("#chart-underwater").innerHTML = '<div class="flex h-full items-center justify-center text-sm text-rose-500 font-mono bg-gray-900/50 border border-rose-900/50 rounded p-4 text-center">⚠ VETOR DE DADOS AUSENTE<br>A IA legada não salvou a curva de drawdown em alta resolução.</div>';
        return;
    }
    if(charts.underwater) charts.underwater.destroy();
    
    const options = {
        series: [{ name: 'Drawdown', data: data.curve }],
        chart: { type: 'area', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#f43f5e'],
        fill: { type: 'gradient', gradient: { shadeIntensity: 1, opacityFrom: 0.5, opacityTo: 0.0, stops: [0, 100] } },
        dataLabels: { enabled: false },
        stroke: { curve: 'stepline', width: 2 },
        xaxis: { type: 'datetime', labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {formatter: v => v + '%', style: {colors: '#9ca3af'}} },
        theme: { mode: 'dark' }
    };
    charts.underwater = new ApexCharts(document.querySelector("#chart-underwater"), options);
    charts.underwater.render();
}

async function loadMfeMae() {
    const data = await safeFetch('/api/v2/setups/TEST_ID/mfe_mae_scatter');
    if(!data) return;
    if(charts.mfemae) charts.mfemae.destroy();
    
    const options = {
        series: [{ name: 'Trades', data: (data.scatter || []).map(d => [d.x, d.y, d.z]) }],
        chart: { type: 'bubble', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#3b82f6'],
        xaxis: { title: { text: 'MFE (%)', style: {color: '#9ca3af'} }, labels: {style: {colors: '#9ca3af'}} },
        yaxis: { title: { text: 'MAE (%)', style: {color: '#9ca3af'} }, labels: {style: {colors: '#9ca3af'}} },
        theme: { mode: 'dark' }
    };
    charts.mfemae = new ApexCharts(document.querySelector("#chart-mfe-mae"), options);
    charts.mfemae.render();
}

async function loadMonteCarlo() {
    const data = await safeFetch('/api/v2/setups/TEST_ID/monte_carlo');
    if(!data) return;
    if(charts.monte) charts.monte.destroy();
    
    const series = (data.curves || []).map((c, i) => ({ name: 'Sim ' + i, data: c }));
    const options = {
        series: series,
        chart: { type: 'line', height: 260, animations: {enabled: false}, toolbar: {show: false}, background: 'transparent' },
        colors: ['#3b82f6', '#10b981', '#f43f5e', '#eab308', '#8b5cf6'],
        stroke: { width: 1, curve: 'straight' },
        xaxis: { labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {style: {colors: '#9ca3af'}} },
        legend: { show: false },
        theme: { mode: 'dark' }
    };
    charts.monte = new ApexCharts(document.querySelector("#chart-monte-carlo"), options);
    charts.monte.render();
}

// =====================================
// PILAR 4: D+1 REALITY ASSURANCE
// =====================================
async function initPilar4() {
    loadEdgeDrift();
    loadSlippage();
    loadContextDrift();
    loadFalsePositives();
}

async function loadEdgeDrift() {
    const data = await safeFetch('/api/v2/audit/edge_drift');
    if(!data) return;
    document.getElementById('edge-drift-table').innerHTML = `
        <table class="w-full text-left text-sm text-gray-300">
            <thead class="bg-gray-800">
                <tr><th class="py-2 px-3">Métrica</th><th class="py-2 px-3">Previsto (Backtest)</th><th class="py-2 px-3">Real (Produção)</th></tr>
            </thead>
            <tbody>
                <tr class="border-b border-gray-800">
                    <td class="py-3 px-3">Winrate</td>
                    <td class="py-3 px-3 font-mono">${data.expected_winrate}%</td>
                    <td class="py-3 px-3 font-mono text-rose-400">${data.real_winrate}%</td>
                </tr>
                <tr>
                    <td class="py-3 px-3">Expectância</td>
                    <td class="py-3 px-3 font-mono">${fm.format(data.expected_expectancy)}</td>
                    <td class="py-3 px-3 font-mono text-rose-400">${fm.format(data.real_expectancy)}</td>
                </tr>
            </tbody>
        </table>
    `;
}

async function loadSlippage() {
    const data = await safeFetch('/api/v2/audit/slippage_histogram');
    if(!data) return;
    if(charts.slip) charts.slip.destroy();
    const options = {
        series: [{ name: 'Trades', data: data.counts && data.counts.length > 0 ? data.counts : [0] }],
        chart: { type: 'bar', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#eab308'],
        plotOptions: { bar: { borderRadius: 4, columnWidth: '60%' } },
        xaxis: { categories: data.bins && data.bins.length > 0 ? data.bins : ['Aguardando Amostragem'], labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {style: {colors: '#9ca3af'}} },
        theme: { mode: 'dark' }
    };
    charts.slip = new ApexCharts(document.querySelector("#chart-slippage"), options);
    charts.slip.render();
}

async function loadContextDrift() {
    const data = await safeFetch('/api/v2/audit/context_drift');
    if(!data) return;
    if(charts.context) charts.context.destroy();
    const options = {
        series: [
            { name: 'Bull', data: [data.backtest.bull, data.production.bull] },
            { name: 'Bear', data: [data.backtest.bear, data.production.bear] },
            { name: 'Chop', data: [data.backtest.chop, data.production.chop] }
        ],
        chart: { type: 'bar', stacked: true, stackType: '100%', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#10b981', '#f43f5e', '#6b7280'],
        xaxis: { categories: ['Backtest', 'Production'], labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {style: {colors: '#9ca3af'}} },
        theme: { mode: 'dark' }
    };
    charts.context = new ApexCharts(document.querySelector("#chart-context-drift"), options);
    charts.context.render();
}

async function loadFalsePositives() {
    const data = await safeFetch('/api/v2/audit/false_positives');
    if(!data) return;
    if(charts.falsepos) charts.falsepos.destroy();
    const options = {
        series: [{ data: (data || []).map(d => ({ x: d.name, y: d.value })) }],
        chart: { type: 'treemap', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#f43f5e', '#fb923c', '#eab308'],
        theme: { mode: 'dark' }
    };
    charts.falsepos = new ApexCharts(document.querySelector("#chart-false-positives"), options);
    charts.falsepos.render();
}

// =====================================
// PILAR 5: EVOLUTION FACTORY
// =====================================

let evoInterval = null;

async function pollEvolutionStatus() {
    const data = await safeFetch('/api/v2/evolution/status');
    if(!data) return;
    
    const pb = document.getElementById('evo-progress-bar');
    if(pb) pb.style.width = data.progress + '%';
    const pt = document.getElementById('evo-progress-text');
    if(pt) pt.innerText = data.progress + '%';
    const ephase = document.getElementById('evo-phase');
    if(ephase) ephase.innerText = (data.phase || 0) + '/4';
    const eas = document.getElementById('evo-assets');
    if(eas) eas.innerText = (data.assets || 0) + '/' + (data.total_assets || 68);
    const eg = document.getElementById('evo-generated');
    if(eg) eg.innerText = (data.generated || 0) + '/' + (data.total_generated || 2720);
    const ep = document.getElementById('evo-promoted');
    if(ep) ep.innerText = data.promoted;
    const al = document.getElementById('evo-ai-log');
    if(al) al.innerText = data.log || "Aguardando matriz genética...";
    
    const badge = document.getElementById('evo-status-badge');
    if(badge) {
        const s = (data.status || '').toUpperCase();
        if(s === 'RUNNING' || s === 'PROCESSING' || s === 'PENDING') {
            badge.className = 'px-2 py-1 text-xs rounded bg-blue-900/50 text-blue-400 border border-blue-800 animate-pulse';
            badge.innerText = 'PROCESSING';
        } else if(s === 'COMPLETED') {
            badge.className = 'px-2 py-1 text-xs rounded bg-emerald-900/50 text-emerald-400 border border-emerald-800';
            badge.innerText = 'COMPLETED';
        } else {
            badge.className = 'px-2 py-1 text-xs rounded bg-gray-800 text-gray-400';
            badge.innerText = 'IDLE';
        }
    }
}

async function initPilar5() {
    loadProducts(); // Sincroniza lista de produtos para o dropdown de evolução
    pollEvolutionStatus();
    if(evoInterval) clearInterval(evoInterval);
    evoInterval = setInterval(pollEvolutionStatus, 2000);
}


async function loadActiveJobs() {
    const data = await safeFetch('/api/v2/evolution/active_jobs');
    if(!data) return;
    const cont = document.getElementById('active-jobs-list');
    cont.innerHTML = '';
    if(!data || data.length===0) { document.getElementById('active-jobs-list').innerHTML = '<div class="text-gray-500 text-sm italic">Aguardando Amostragem Real (D+1)... Sem Jobs na Fila.</div>'; return; } data.forEach(j => {
        cont.innerHTML += `
            <div class="bg-gray-800/50 p-4 rounded border border-gray-700">
                <div class="flex justify-between items-center mb-2">
                    <span class="text-sm font-bold text-blue-400">${j.job_id} | ${j.asset} (Wave ${j.wave})</span>
                    <span class="text-xs text-gray-400">${j.phase}</span>
                </div>
                <div class="w-full bg-gray-700 rounded-full h-2.5">
                    <div class="bg-blue-500 h-2.5 rounded-full" style="width: ${j.completion_pct}%"></div>
                </div>
            </div>
        `;
    });
}

async function loadMutations() {
    const data = await safeFetch('/api/v2/evolution/jobs/MOCK/mutations');
    if(!data) return;
    const cont = document.getElementById('mutation-tracker-table');
    if(!data || data.length === 0) { cont.innerHTML = '<div class="text-gray-500 text-sm italic">Nenhuma mutação observada hoje.</div>'; return; }
    cont.innerHTML = `
        <table class="w-full text-left text-sm text-gray-300">
            <thead class="bg-gray-800 text-xs"><tr><th class="p-2">Parent</th><th class="p-2">Mutação</th><th class="p-2">WR (O->N)</th><th class="p-2">Gate</th></tr></thead>
            <tbody>
                ${(data || []).map(d => `
                    <tr class="border-b border-gray-800">
                        <td class="p-2 font-mono text-gray-500">${d.parent_id}</td>
                        <td class="p-2 text-blue-400 text-xs">${d.mutacao_texto}</td>
                        <td class="p-2 text-emerald-400 font-mono">${d.old_wr}% -> ${d.new_wr}%</td>
                        <td class="p-2 font-bold ${d.gate_decision === 'PROMOTED' ? 'text-emerald-500' : 'text-rose-500'}">${d.gate_decision}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

async function loadDossier() {
    const data = await safeFetch('/api/v2/evolution/jobs/MOCK/ai_dossier');
    if(!data) return;
    // Server returns HTML wrapped in JSON
    document.getElementById('ai-dossier-content').innerHTML = data.html || data;
}


// Evolution Start Hook
document.addEventListener('DOMContentLoaded', () => {
    const evoForm = document.getElementById('evo-start-form');
    if(evoForm) {
        evoForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const payload = {
                product: document.getElementById('evo-req-product').value,
                bias: document.getElementById('evo-req-bias').value,
                min_promoted: 0
            };
            
            try {
                const r = await fetch('/api/v2/evolution/start', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                if(r.ok) {
                    const resData = await r.json();
                    alert("✅ SUCESSO: " + resData.message);
                    // Switch view to Pilar 5 to watch it live
                    switchView('pilar5');
                } else {
                    alert("❌ ERRO: Falha ao comunicar com o servidor.");
                }
            } catch(e) {
                console.error(e);
            }
        });
    }
});

// =====================================
// PILAR 6: HUB DE PRODUTOS
// =====================================

async function initPilar6() {
    loadProducts();
}

async function loadProducts() {
    const data = await safeFetch('/api/v4/products');
    const tbody = document.getElementById('products-table-body');
    if(!tbody) return;
    
    if(!data || !data.data || data.data.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-center p-4 text-gray-500 text-sm">Nenhum produto cadastrado.</td></tr>';
        return;
    }
    
    tbody.innerHTML = '';
    data.data.forEach(p => {
        // Tenta extrair a cesta de ativos e a politica dos sub_parametros
        const sp = p.sub_parameters || {};
        const assetsCount = (sp.basket || []).length;
        const targetSharpe = sp.target_sharpe || 1.5;
        
        tbody.innerHTML += `
            <tr class="border-b border-gray-800 hover:bg-gray-800/50">
                <td class="px-4 py-3">
                    <div class="font-medium text-blue-300">${p.type_name}</div>
                    <div class="text-[10px] text-gray-500">${p.trade_type} | ${p.exchange} | Teto: ${sp.max_positions || 5} | Sharpe: ${targetSharpe}</div>
                </td>
                <td class="px-4 py-3 text-gray-400 font-mono">${fm.format(p.initial_capital)}</td>
                <td class="px-4 py-3 text-emerald-400 font-mono text-xs">${assetsCount} Ativos</td>
                <td class="px-4 py-3 text-right space-x-2">
                    <button onclick="editProduct(${p.id})" class="text-xs text-blue-400 hover:text-blue-300">Editar</button>
                    <button onclick="deleteProduct(${p.id})" class="text-xs text-rose-400 hover:text-rose-300">Excluir</button>
                </td>
            </tr>
        `;
    });
    
    // Auto-populate the Evolution Request dropdown
    const evoReqProduct = document.getElementById('evo-req-product');
    if (evoReqProduct) {
        evoReqProduct.innerHTML = '';
        data.data.forEach(p => {
            const opt = document.createElement('option');
            opt.value = p.type_name;
            opt.innerText = `${p.type_name} (${p.exchange || 'B3'})`;
            evoReqProduct.appendChild(opt);
        });
    }
}

async function deleteProduct(id) {
    if(!confirm("Tem certeza que deseja excluir este produto institucional?")) return;
    try {
        const r = await fetch(`/api/v4/products/${id}`, { method: 'DELETE' });
        if(r.ok) {
            alert("Produto excluído com sucesso.");
            loadProducts();
        } else {
            alert("Erro ao excluir produto.");
        }
    } catch(e) {
        console.error(e);
        alert("Erro de conexão.");
    }
}

let editingProductId = null;

async function editProduct(id) {
    const data = await safeFetch('/api/v4/products');
    const product = data.data.find(p => p.id === id);
    if(!product) return;

    editingProductId = id;
    const sp = product.sub_parameters || {};
    
    document.getElementById('prod-name').value = product.type_name;
    document.getElementById('prod-type').value = product.trade_type;
    document.getElementById('prod-market').value = product.exchange;
    document.getElementById('prod-capital').value = product.initial_capital;
    
    document.getElementById('prod-positions').value = sp.max_positions || 5;
    document.getElementById('prod-leverage').value = sp.leverage || 1;
    document.getElementById('prod-reinvestment').value = sp.reinvestment_policy || 'Fixa';
    document.getElementById('prod-target-sharpe').value = sp.target_sharpe || 1.5;
    document.getElementById('prod-target-winrate').value = sp.target_winrate || 60;
    document.getElementById('prod-target-dd').value = sp.target_dd || 15;
    
    // Basket handling
    const basketSelect = document.getElementById('prod-basket');
    // We don't know the basket name, so we'll default to CUSTOM and show the assets
    basketSelect.value = 'CUSTOM';
    const customInput = document.getElementById('prod-custom-assets');
    customInput.classList.remove('hidden');
    customInput.value = (sp.basket || []).join(', ');
    
    const submitBtn = document.querySelector('#product-registration-form button[type="submit"]');
    submitBtn.innerText = "Salvar Alterações (Update)";
    submitBtn.classList.remove('bg-emerald-600');
    submitBtn.classList.add('bg-blue-600');
    
    // Scroll to form
    document.getElementById('product-registration-form').scrollIntoView({ behavior: 'smooth' });
}

document.addEventListener('DOMContentLoaded', () => {
    const pForm = document.getElementById('product-registration-form');
    if(pForm) {
        const basketSelect = document.getElementById('prod-basket');
        const customInput = document.getElementById('prod-custom-assets');
        if (basketSelect && customInput) {
            basketSelect.addEventListener('change', (e) => {
                if (e.target.value === 'CUSTOM') {
                    customInput.classList.remove('hidden');
                    customInput.setAttribute('required', 'true');
                } else {
                    customInput.classList.add('hidden');
                    customInput.removeAttribute('required');
                }
            });
        }

        pForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const BASKETS = {
                "B3_68": ["VALE3.SA", "PETR4.SA", "ITUB4.SA", "BBDC4.SA", "B3SA3.SA", "ABEV3.SA", "WEGE3.SA", "RENT3.SA", "ELET3.SA", "BBAS3.SA", "RADL3.SA", "SUZB3.SA", "BPAC11.SA", "EQTL3.SA", "CSNA3.SA", "PRIO3.SA", "JBSS3.SA", "GGBR4.SA", "LREN3.SA", "RDOR3.SA", "HAPV3.SA", "RAIL3.SA", "VIVT3.SA", "SBSP3.SA", "CPLE6.SA", "CMIG4.SA", "TOTS3.SA", "KLBN11.SA", "ENEV3.SA", "EGIE3.SA", "CCRO3.SA", "VAMO3.SA", "ASAI3.SA", "CSAN3.SA", "BRFS3.SA", "ARZZ3.SA", "CYRE3.SA", "MULT3.SA", "TAEE11.SA", "CPFE3.SA", "CRFB3.SA", "SMTO3.SA", "EMBR3.SA", "YDUQ3.SA", "ALPA4.SA", "NTCO3.SA", "CVCB3.SA", "TIMS3.SA", "GOAU4.SA", "UGPA3.SA", "MGLU3.SA", "MRVE3.SA", "MRFG3.SA", "BEEF3.SA", "PCAR3.SA", "QUAL3.SA", "USIM5.SA", "BRAP4.SA", "SOMA3.SA", "DXCO3.SA", "AZUL4.SA", "GOLL4.SA", "PETZ3.SA", "CASH3.SA", "LWSA3.SA", "VIIA3.SA", "AMER3.SA", "CIEL3.SA"],
                "B3_TOP_15": ["VALE3.SA", "PETR4.SA", "ITUB4.SA", "BBDC4.SA", "B3SA3.SA", "ABEV3.SA", "WEGE3.SA", "RENT3.SA", "ELET3.SA", "BBAS3.SA", "SUZB3.SA", "BPAC11.SA", "EQTL3.SA", "CSNA3.SA", "PRIO3.SA"],
                "CRYPTO_TOP_10": ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT", "AVAXUSDT", "DOGEUSDT", "DOTUSDT", "MATICUSDT"],
                "CRYPTO_NEW_100": ["PEPEUSDT", "SUIUSDT", "APTUSDT", "ARBUSDT", "OPUSDT", "SEIUSDT", "TIAUSDT", "MANTAUSDT", "ALTUSDT", "JUPUSDT"],
                "NASDAQ_TOP_20": ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "AVGO", "PEP", "COST", "CSCO", "TMUS", "ADBE", "TXN", "CMCSA", "AMD", "NFLX", "INTC", "AMGN", "HON"]
            };

            const basketType = document.getElementById('prod-basket').value;
            let assetList = [];
            
            if (basketType === 'CUSTOM') {
                const rawAssets = document.getElementById('prod-custom-assets').value;
                assetList = rawAssets.split(',').map(a => a.trim().toUpperCase()).filter(a => a.length > 0);
            } else {
                assetList = BASKETS[basketType] || [];
            }
            
            const payload = {
                type_name: document.getElementById('prod-name').value,
                product: document.getElementById('prod-name').value.replace(/[^A-Z0-9]/ig, "_").toUpperCase(),
                trade_type: document.getElementById('prod-type').value,
                exchange: document.getElementById('prod-market').value,
                initial_capital: parseFloat(document.getElementById('prod-capital').value),
                sub_parameters: {
                    max_positions: parseInt(document.getElementById('prod-positions').value),
                    leverage: parseInt(document.getElementById('prod-leverage').value),
                    reinvestment_policy: document.getElementById('prod-reinvestment').value,
                    target_sharpe: parseFloat(document.getElementById('prod-target-sharpe').value),
                    target_winrate: parseFloat(document.getElementById('prod-target-winrate').value),
                    target_dd: parseFloat(document.getElementById('prod-target-dd').value),
                    basket: assetList
                }
            };
            
            try {
                const url = editingProductId ? `/api/v4/products/${editingProductId}` : '/api/v4/products';
                const method = editingProductId ? 'PUT' : 'POST';
                
                const r = await fetch(url, {
                    method: method,
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                
                if(r.ok) {
                    alert(editingProductId ? "✅ Produto Atualizado!" : "✅ Produto Institucional criado com sucesso!");
                    pForm.reset();
                    editingProductId = null;
                    const submitBtn = document.querySelector('#product-registration-form button[type="submit"]');
                    submitBtn.innerText = "Gravar Parâmetros e Criar Produto";
                    submitBtn.classList.add('bg-emerald-600');
                    submitBtn.classList.remove('bg-blue-600');
                    
                    loadProducts();
                } else {
                    const err = await r.json();
                    alert("❌ Falha: " + (err.message || 'Erro no servidor'));
                }
            } catch(e) {
                console.error(e);
                alert("❌ Erro de conexão.");
            }
        });
    }
});
