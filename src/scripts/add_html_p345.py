import os

template_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))

with open(template_path, "r", encoding="utf-8") as f:
    html = f.read()

# 1. Unlock Menu Items
old_menu = """            <a href="#" class="flex items-center px-6 py-3 text-sm text-gray-500 cursor-not-allowed">
                <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>
                Setup Gov (Locked)
            </a>"""

new_menu = """            <a href="#" onclick="switchTab('pilar3')" id="nav-pilar3" class="nav-item flex items-center px-6 py-3 text-sm text-gray-300 hover:bg-gray-800 transition-colors">
                <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>
                Setup Governance
            </a>
            <a href="#" onclick="switchTab('pilar4')" id="nav-pilar4" class="nav-item flex items-center px-6 py-3 text-sm text-gray-300 hover:bg-gray-800 transition-colors">
                <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                D+1 Reality Assurance
            </a>
            <a href="#" onclick="switchTab('pilar5')" id="nav-pilar5" class="nav-item flex items-center px-6 py-3 text-sm text-gray-300 hover:bg-gray-800 transition-colors">
                <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z"></path></svg>
                Evolution Factory
            </a>"""

html = html.replace(old_menu, new_menu)

# 2. Add containers for P3, P4, P5
containers = """
        <div class="flex-1 overflow-y-auto pr-2 pb-10 space-y-6 hidden" id="pilar3-container">
            <!-- PILAR 3: SETUP GOVERNANCE -->
            <div class="glass-panel p-6">
                <h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Catálogo Mestre de Setups</h3>
                <div class="overflow-x-auto">
                    <table class="w-full text-sm text-left text-gray-400">
                        <thead class="text-xs text-gray-500 uppercase bg-gray-800/80">
                            <tr>
                                <th class="px-4 py-3">ID</th>
                                <th class="px-4 py-3">Tipo</th>
                                <th class="px-4 py-3">Status</th>
                                <th class="px-4 py-3">Winrate</th>
                                <th class="px-4 py-3 text-right">Net Profit</th>
                            </tr>
                        </thead>
                        <tbody id="catalog-body"></tbody>
                    </table>
                </div>
            </div>
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div class="glass-panel p-6"><h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Underwater Drawdown Chart</h3><div id="chart-underwater" class="h-64"></div></div>
                <div class="glass-panel p-6"><h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">MFE/MAE Scatter Plot</h3><div id="chart-mfe-mae" class="h-64"></div></div>
            </div>
            <div class="glass-panel p-6"><h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Monte Carlo Spaghetti Chart (100 Curves)</h3><div id="chart-monte-carlo" class="h-64"></div></div>
        </div>

        <div class="flex-1 overflow-y-auto pr-2 pb-10 space-y-6 hidden" id="pilar4-container">
            <!-- PILAR 4: D+1 REALITY ASSURANCE -->
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div class="glass-panel p-6">
                    <h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Edge Previsto vs Realizado</h3>
                    <div id="edge-drift-table"></div>
                </div>
                <div class="glass-panel p-6">
                    <h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Slippage Distribution Histogram</h3>
                    <div id="chart-slippage" class="h-64"></div>
                </div>
            </div>
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div class="glass-panel p-6"><h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Context Drift Tracker</h3><div id="chart-context-drift" class="h-64"></div></div>
                <div class="glass-panel p-6 col-span-2"><h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">False Positives Analysis (Treemap)</h3><div id="chart-false-positives" class="h-64"></div></div>
            </div>
        </div>

        <div class="flex-1 overflow-y-auto pr-2 pb-10 space-y-6 hidden" id="pilar5-container">
            <!-- PILAR 5: EVOLUTION FACTORY -->
            <div class="glass-panel p-6">
                <h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Real-Time Job Tracker</h3>
                <div id="active-jobs-list" class="space-y-4"></div>
            </div>
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div class="glass-panel p-6">
                    <h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">Mutation Tracker (HFT)</h3>
                    <div id="mutation-tracker-table"></div>
                </div>
                <div class="glass-panel p-6">
                    <h3 class="text-sm text-gray-300 font-semibold mb-4 border-b border-gray-700 pb-2">AI PHD Historical Dossier</h3>
                    <div id="ai-dossier-content" class="text-sm text-gray-300"></div>
                </div>
            </div>
        </div>
"""

html = html.replace('</main>', containers + '\n    </main>')

# 3. Update switchTab JS logic
old_js = """            if(pilar === 'pilar1') {
                document.getElementById('view-title').innerText = 'Global Command Center';
                initPilar1();
            } else if (pilar === 'pilar2') {
                document.getElementById('view-title').innerText = 'Asset Management Fund';
                initPilar2();
            }"""
            
new_js = """            document.getElementById('pilar3-container')?.classList.add('hidden');
            document.getElementById('pilar4-container')?.classList.add('hidden');
            document.getElementById('pilar5-container')?.classList.add('hidden');
            document.getElementById(pilar + '-container')?.classList.remove('hidden');

            const titles = {
                'pilar1': 'Global Command Center',
                'pilar2': 'Asset Management Fund',
                'pilar3': 'Setup Governance & Overfit Check',
                'pilar4': 'D+1 Reality Assurance',
                'pilar5': 'Evolution Factory & AI PHD'
            };
            document.getElementById('view-title').innerText = titles[pilar];
            
            if(pilar === 'pilar1') initPilar1();
            if(pilar === 'pilar2') initPilar2();
            if(pilar === 'pilar3') initPilar3();
            if(pilar === 'pilar4') initPilar4();
            if(pilar === 'pilar5') initPilar5();"""

html = html.replace(old_js, new_js)

with open(template_path, "w", encoding="utf-8") as f:
    f.write(html)
print("HTML for P3/P4/P5 appended.")
