import time
import sys
import os

sys.path.append(os.path.abspath("."))
from digest_agent.utils.fetchers import fetch_all_sources

start = time.time()
items = fetch_all_sources()
end = time.time()

print(f"Fetched {len(items)} items in {end - start:.2f} seconds!")
