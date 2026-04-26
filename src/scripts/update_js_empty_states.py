import os
import re

js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

with open(js_path, "r", encoding="utf-8") as f:
    js = f.read()

# Replace MOCK endpoints
js = js.replace('/api/v2/setups/MOCK/underwater_curve', '/api/v2/setups/TEST_ID/underwater_curve')
js = js.replace('/api/v2/setups/MOCK/mfe_mae_scatter', '/api/v2/setups/TEST_ID/mfe_mae_scatter')
js = js.replace('/api/v2/setups/MOCK/monte_carlo', '/api/v2/setups/TEST_ID/monte_carlo')

# Inject empty states for Underwater
uw_pattern = r"async function loadUnderwater\(\) \{[\s\S]*?charts\.underwater\.render\(\);\s*\}"
uw_new = """async function loadUnderwater() {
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
}"""
js = re.sub(uw_pattern, uw_new, js)

# MFE/MAE
mfe_pattern = r"async function loadMfeMae\(\) \{[\s\S]*?charts\.mfe_mae\.render\(\);\s*\}"
mfe_new = """async function loadMfeMae() {
    const data = await safeFetch('/api/v2/setups/TEST_ID/mfe_mae_scatter');
    if(!data || !data.scatter || data.scatter.length === 0) {
        document.querySelector("#chart-mfe-mae").innerHTML = '<div class="flex h-full items-center justify-center text-sm text-rose-500 font-mono bg-gray-900/50 border border-rose-900/50 rounded p-4 text-center">⚠ VETOR DE DADOS AUSENTE<br>A matriz de covariância MFE/MAE não foi extraída na geração.</div>';
        return;
    }
    if(charts.mfe_mae) charts.mfe_mae.destroy();
    
    const options = {
        series: [{ name: 'Trades', data: data.scatter }],
        chart: { type: 'scatter', height: 260, toolbar: {show: false}, background: 'transparent' },
        colors: ['#3b82f6'],
        xaxis: { title: { text: 'MFE (%)', style: {color: '#9ca3af'} }, labels: {style: {colors: '#9ca3af'}} },
        yaxis: { title: { text: 'MAE (%)', style: {color: '#9ca3af'} }, labels: {style: {colors: '#9ca3af'}} },
        theme: { mode: 'dark' }
    };
    charts.mfe_mae = new ApexCharts(document.querySelector("#chart-mfe-mae"), options);
    charts.mfe_mae.render();
}"""
js = re.sub(mfe_pattern, mfe_new, js)

# Monte Carlo
mc_pattern = r"async function loadMonteCarlo\(\) \{[\s\S]*?charts\.monte_carlo\.render\(\);\s*\}"
mc_new = """async function loadMonteCarlo() {
    const data = await safeFetch('/api/v2/setups/TEST_ID/monte_carlo');
    if(!data || !data.curves || data.curves.length === 0) {
        document.querySelector("#chart-monte-carlo").innerHTML = '<div class="flex h-full items-center justify-center text-sm text-emerald-500 font-mono bg-gray-900/50 border border-emerald-900/50 rounded p-4 text-center">⏳ AGUARDANDO NOVA RODADA DE EVOLUÇÃO<br>O teste de estresse estocástico (N=100) requer nova computação HPC.</div>';
        return;
    }
    if(charts.monte_carlo) charts.monte_carlo.destroy();
    
    const options = {
        series: data.curves.map((c, i) => ({ name: 'Path '+(i+1), data: c })),
        chart: { type: 'line', height: 260, animations: {enabled: false}, toolbar: {show: false}, background: 'transparent' },
        colors: ['#3b82f6', '#10b981', '#f43f5e', '#8b5cf6', '#eab308'],
        stroke: { width: 1, curve: 'straight', opacity: 0.3 },
        dataLabels: { enabled: false },
        xaxis: { type: 'numeric', labels: {style: {colors: '#9ca3af'}} },
        yaxis: { labels: {formatter: v => 'R$ ' + v.toFixed(0), style: {colors: '#9ca3af'}} },
        legend: { show: false },
        theme: { mode: 'dark' }
    };
    charts.monte_carlo = new ApexCharts(document.querySelector("#chart-monte-carlo"), options);
    charts.monte_carlo.render();
}"""
js = re.sub(mc_pattern, mc_new, js)

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js)

print("JS charts protected with empty states.")
