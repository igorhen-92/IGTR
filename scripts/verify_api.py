import asyncio
from dotenv import load_dotenv
load_dotenv()
from src.dashboard.app import get_evolution_board
import json

async def main():
    res = await get_evolution_board()
    data = json.loads(res.body.decode('utf-8'))
    print(f"Total returns: {data.get('count')}")
    shortlisted = [d for d in data.get("data", []) if d.get('is_shortlisted')]
    print(f"Shortlisted items in API: {len(shortlisted)}")

if __name__ == "__main__":
    asyncio.run(main())
