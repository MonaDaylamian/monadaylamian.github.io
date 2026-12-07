from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit
import re
from pydantic import BaseModel, ConfigDict, field_validator, model_validator


def clean(value: str, limit: int = 500) -> str:
    if not isinstance(value, str):
        raise ValueError('Expected text')
    value = ' '.join(value.split())
    if not value or len(value) > limit or '<' in value or '>' in value:
        raise ValueError('Invalid text')
    return value


def safe_url(value: str) -> str:
    p = urlsplit(value)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.port not in (None, 443) or any(c.isspace() or c in '<>\\' for c in value):
        raise ValueError('Only safe HTTPS URLs are accepted')
    if p.hostname == 'localhost' or '.' not in p.hostname or re.fullmatch(r'[0-9.]+', p.hostname):
        raise ValueError('Public hostname required')
    return value


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Record(Strict):
    id: str
    title: str
    url: str
    category: str
    source: str
    _url = field_validator('url')(safe_url)
    _text = field_validator('title', 'category', 'source')(lambda v: clean(v))


class News(Record):
    published: datetime
    excerpt: str = ''
    @field_validator('published')
    @classmethod
    def aware(cls, v):
        if v.tzinfo is None: raise ValueError('Timezone required')
        return v
    @field_validator('excerpt')
    @classmethod
    def excerpt_safe(cls, v): return clean(v, 280) if v else ''


class Event(Record):
    organizer: str
    description: str
    start: datetime
    end: datetime
    timezone: str
    location: str
    mode: Literal['online','physical','hybrid']
    cost: Literal['free','paid','unknown']
    verified: datetime
    status: Literal['scheduled','cancelled','rescheduled'] = 'scheduled'
    _text2 = field_validator('organizer','description','location')(lambda v: clean(v))
    @model_validator(mode='after')
    def valid_times(self):
        from zoneinfo import ZoneInfo
        zone = ZoneInfo(self.timezone)
        if any(v.tzinfo is None for v in [self.start,self.end,self.verified]) or self.end <= self.start:
            raise ValueError('Invalid event times')
        if any(v.utcoffset() != v.astimezone(zone).utcoffset() for v in [self.start,self.end]):
            raise ValueError('Offset must match event timezone')
        return self


class Repo(Strict):
    name: Literal['MonaDaylamian/Platform-Compass']
    url: Literal['https://github.com/MonaDaylamian/Platform-Compass']
    description: str
    languages: list[str]
    updated: datetime
    release: str | None = None
    release_url: str | None = None
    _text = field_validator('description')(lambda v: clean(v) if v else '')
    @field_validator('release_url')
    @classmethod
    def release_safe(cls,v):
        if v and not v.startswith('https://github.com/MonaDaylamian/Platform-Compass/releases/'): raise ValueError('Non-allowlisted release')
        return safe_url(v) if v else None
    @field_validator('languages')
    @classmethod
    def langs(cls,v): return [clean(x,50) for x in v][:20]
    @field_validator('release')
    @classmethod
    def tag(cls,v): return clean(v,100) if v else None


class SourceState(Strict):
    status: Literal['ok','failed','empty','not_modified']
    last_success: datetime | None = None
    checked: datetime
    etag: str | None = None
    modified: str | None = None


class Report(Strict):
    checked: datetime
    retrieved: int
    accepted: int
    rejected: int
    deduplicated: int
    source_failures: int
    duration_ms: int


class Snapshot(Strict):
    news: list[News] = []
    repositories: list[Repo] = []
    events: list[Event] = []
    sources: dict[str, SourceState] = {}
    report: Report | None = None
