from __future__ import annotations
from dotenv import load_dotenv
from digest_agent.agent import build_graph

def main():
    load_dotenv()
    app = build_graph()
    result = app.invoke({})
    with open("result.json", "w") as f:
        import json
        json.dump(result, f, indent=4)
    #print(result)

if __name__ == "__main__":
    main()