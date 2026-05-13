import sys
sys.path.append('scratch')
import seed_promoted_itub4_fixed

try:
    seed_promoted_itub4_fixed.seed()
except Exception as e:
    print("ERROR:")
    print(str(e)[:500])
