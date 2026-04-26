import os

js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

js_code = """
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
    tbody.innerHTML = '';
    data.forEach(t => {
        const pnlColor = t.pnl >= 0 ? 'text-emerald-400' : 'text-rose-400';
        tbody.innerHTML += `
            <tr class="border-b border-gray-800 hover:bg-gray-800/50 transition-colors cursor-pointer" onclick="alert('Drill-down to '+ '${t.id}')">
                <td class="px-4 py-3 font-mono text-blue-400">${t.id}</td>
                <td class="px-4 py-3 text-xs text-gray-400">${t.type} | ${t.market}</td>
                <td class="px-4 py-3 text-xs font-bold text-emerald-400">${t.status}</td>
                <td class="px-4 py-3 text-gray-300">${t.winrate}%</td>
                <td class="px-4 py-3 text-right font-mono font-bold ${pnlColor}">${fm.format(t.pnl)}</td>
            </tr>
        `;
    });
}

async function loadUnderwater() {
    const data = await safeFetch('/api/v2/setups/MOCK/underwater_curve');
    if(!data) return;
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
    const data = await safeFetch('/api/v2/setups/MOCK/mfe_mae_scatter');
    if(!data) return;
    if(charts.mfemae) charts.mfemae.destroy();
    
    const options = {
        series: [{ name: 'Trades', data: data.scatter.map(d => [d.x, d.y, d.z]) }],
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
    const data = await safeFetch('/api/v2/setups/MOCK/monte_carlo');
    if(!data) return;
    if(charts.monte) charts.monte.destroy();
    
    const series = data.curves.map((c, i) => ({ name: 'Sim ' + i, data: c }));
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
        series: [{ name: 'Trades', data: data.counts }],
        chart: { type: 'bar', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#eab308'],
        plotOptions: { bar: { borderRadius: 4, columnWidth: '60%' } },
        xaxis: { categories: data.bins, labels: {style: {colors: '#9ca3af'}} },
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
        series: [{ data: data.map(d => ({ x: d.name, y: d.value })) }],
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
async function initPilar5() {
    loadActiveJobs();
    loadMutations();
    loadDossier();
}

async function loadActiveJobs() {
    const data = await safeFetch('/api/v2/evolution/active_jobs');
    if(!data) return;
    const cont = document.getElementById('active-jobs-list');
    cont.innerHTML = '';
    data.forEach(j => {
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
    cont.innerHTML = `
        <table class="w-full text-left text-sm text-gray-300">
            <thead class="bg-gray-800 text-xs"><tr><th class="p-2">Parent</th><th class="p-2">Mutação</th><th class="p-2">WR (O->N)</th><th class="p-2">Gate</th></tr></thead>
            <tbody>
                ${data.map(d => `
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
    // Server returns HTML directly because we rendered Markdown on the backend!
    document.getElementById('ai-dossier-content').innerHTML = data;
}

"""

with open(js_path, "a", encoding="utf-8") as f:
    f.write("\n" + js_code)

print("JS for P3/P4/P5 appended.")
