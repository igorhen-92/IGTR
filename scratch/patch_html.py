import os

app_path = r'C:\Projetos\IGTR\src\dashboard\templates\app_v7.html'
with open(app_path, 'r', encoding='utf-8') as f:
    content = f.read()

new_badge = '''
                    <span id="market-freshness-badge" class="gov-box backdrop-blur-sm bg-black/80" style="padding: 4px 8px; font-size: 10px; margin-bottom: 0; border: 1px solid rgba(255,255,255,0.1);">MARKET DATA: CHECANDO...</span>
'''

target_string = '''<span id="active-product-badge" class="gov-box interactable backdrop-blur-sm bg-indigo-950/80" onclick="window.navigateTo('view-products')" style="padding: 4px 8px; font-size: 10px; border-color: #4338ca; cursor:pointer; margin-bottom: 0;">PRODUTO: SWING TRADE CURTO</span>'''

# We also need to add a script to poll /api/v1/health/market_data
script_injection = '''
        async function fetchMarketFreshness() {
            try {
                let res = await fetch('/api/v1/health/market_data');
                let data = await res.json();
                let badge = document.getElementById('market-freshness-badge');
                if (data.alert) {
                    badge.className = "gov-box backdrop-blur-sm bg-red-900/80 font-bold pulse-vibe";
                    badge.style.borderColor = "#ef4444";
                    badge.style.color = "#fca5a5";
                    badge.innerHTML = "?? MARKET DATA STALE: " + data.freshness_hours + "h";
                } else {
                    badge.className = "gov-box backdrop-blur-sm bg-emerald-900/80";
                    badge.style.borderColor = "#10b981";
                    badge.style.color = "#6ee7b7";
                    badge.innerHTML = "? MARKET DATA: D-" + Math.max(0, Math.floor(data.freshness_hours / 24)) + " (" + data.freshness_hours + "h)";
                }
            } catch (e) {
                console.error(e);
            }
        }
        setInterval(fetchMarketFreshness, 60000); // 1 min
        setTimeout(fetchMarketFreshness, 1000);
'''

target_script_location = '''function fetchAppStatus() {'''

if target_string in content:
    content = content.replace(target_string, target_string + new_badge)
    
    if target_script_location in content and 'fetchMarketFreshness' not in content:
        content = content.replace(target_script_location, script_injection + "\n\n" + target_script_location)
        
    with open(app_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Success HTML Patch")
else:
    print("Target HTML not found")
