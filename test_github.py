import sys
import os
sys.path.append(os.path.abspath("."))
from digest_agent.utils.fetchers import fetch_github_trending
print(fetch_github_trending())
