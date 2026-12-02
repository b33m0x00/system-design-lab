from datetime import datetime

from pydantic import BaseModel, HttpUrl, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class CreateLinkRequest(CamelModel):
    long_url: HttpUrl = Field(max_length=2048)
    campaign_id: str = Field(min_length=1, max_length=100)


class LinkResponse(CamelModel):
    code: str
    short_url: HttpUrl
    long_url: HttpUrl
    campaign_id: str


class StatsResponse(CamelModel):
    code: str
    clicks: int
    updated_at: datetime | None = None
