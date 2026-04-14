// State Management
const STATE = {
    currentView: 'view-ranking', // view-ranking, view-setup-detail, view-health
    currentSetupId: null,
    filters: { asset: 'ALL', regime: 'ALL', timeframe: 'ALL' }
};

// Mock API Call (Would be fetch in prod)
async function fetchSetups() {
    const res = await fetch('/api/v4/setups');
    return await res.json();
}

async function fetchSetupDetail(id) {
    const res = await fetch(`/api/v4/setup/${id}`);
    return await res.json();
}

async function fetchSystemHealth() {
    const res = await fetch('/api/v4/health');
    return await res.json();
}

// Navigation
function navigateTo(viewId, setupId = null) {
    document.querySelectorAll('.view-content').forEach(el => el.classList.add('hidden'));
    document.getElementById(viewId).classList.remove('hidden');
    
    document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
    
    if (viewId === 'view-ranking') {
        document.getElementById('nav-ranking').classList.add('active');
        renderRanking();
    } else if (viewId === 'view-health') {
        document.getElementById('nav-health').classList.add('active');
        renderHealth();
    } else if (viewId === 'view-setup-detail') {
        STATE.currentSetupId = setupId;
        renderSetupDetail(setupId);
    }
}

// Render: Ranking View
async function renderRanking() {
    const setups = await fetchSetups();
    const tbody = document.getElementById('ranking-tbody');
    tbody.innerHTML = '';
    
    setups.forEach(s => {
        const tr = document.createElement('tr');
        tr.onclick = () => navigateTo('view-setup-detail', s.id);
        
        let classBadge = s.classification === 'All Weather' ? 'badge-aw' : (s.classification === 'Regime Specific' ? 'badge-rs' : 'badge-ex');
        
        tr.innerHTML = `
            <td class="font-600">${s.id}</td>
            <td>${s.name}</td>
            <td class="mono">${s.type}</td>
            <td class="mono">${s.metrics.sharpe.toFixed(2)}</td>
            <td class="mono ${s.metrics.expectancy > 0 ? 'text-positive': ''}">${s.metrics.expectancy.toFixed(2)}</td>
            <td class="mono text-negative">${s.metrics.drawdown.toFixed(1)}%</td>
            <td><span class="badge ${classBadge}">${s.classification}</span></td>
        `;
        tbody.appendChild(tr);
    });
}

// Render: Setup Detail View
async function renderSetupDetail(id) {
    const data = await fetchSetupDetail(id);
    document.getElementById('detail-title').innerText = `${data.id}: ${data.name}`;
    document.getElementById('detail-subtitle').innerText = `Type: ${data.type} | Classification: ${data.classification} | Baseline: ${data.asset_baseline}`;
    
    // AgentAnalytics Curation Banner
    const curationBox = document.getElementById('analytics-curation');
    curationBox.innerHTML = `
        <div style="display:flex; gap: 16px; align-items: start;">
            <div style="background: var(--bg-hover); padding: 8px; border-radius: 4px; font-weight: 600; font-size: 11px; letter-spacing: 0.05em; color: var(--semantic-info);">AGENT ANALYTICS</div>
            <div>
                <p style="margin-bottom: 4px; color: var(--text-primary);">${data.curation.executive_summary}</p>
                <p style="color: var(--text-secondary); font-size: 12px;">Primary Risk: ${data.curation.primary_risk}</p>
            </div>
        </div>
    `;

    // Populate Tab 1: Overview
    document.getElementById('tab1-score').innerText = data.metrics.overall_score;
    document.getElementById('tab1-sharpe').innerText = data.metrics.sharpe.toFixed(2);
    document.getElementById('tab1-winrate').innerText = data.metrics.winrate + '%';
    
    // Tab switching logic is initialized elsewhere
    switchTab('tab-1');
}

// Render: Health View
async function renderHealth() {
    const data = await fetchSystemHealth();
    document.getElementById('health-risk').innerText = data.global_risk + '%';
    document.getElementById('health-exposure').innerText = data.gross_exposure + '%';
    document.getElementById('health-status').innerText = data.status;
}

// Tab Switching Builder
function switchTab(tabId) {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    
    document.querySelector(`[data-tab="${tabId}"]`).classList.add('active');
    document.getElementById(tabId).classList.add('active');
}

// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    // Nav links
    document.getElementById('nav-ranking').onclick = () => navigateTo('view-ranking');
    document.getElementById('nav-health').onclick = () => navigateTo('view-health');
    
    // Detail Tabs
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.onclick = (e) => switchTab(e.target.getAttribute('data-tab'));
    });

    // Initial Load
    navigateTo('view-ranking');
});
