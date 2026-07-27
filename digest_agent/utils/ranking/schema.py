from pydantic import BaseModel

class RankedItems(BaseModel):

    top_news: list[int]

    top_repos: list[int]

    top_models: list[int]