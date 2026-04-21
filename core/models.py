from dataclasses import dataclass, asdict
from typing import Optional
import json

@dataclass
class Cookie:
    name: str
    value: str
    domain: str
    path: str
    expires: Optional[float]
    secure: bool
    http_only: bool
    browser: str

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict())
