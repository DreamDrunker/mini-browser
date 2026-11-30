from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class DataTarget:
    media_type: str
    data: str


@dataclass(frozen=True)
class FileTarget:
    path: str


@dataclass(frozen=True)
class ServerKey:
    scheme: Literal["http", "https"]
    host: str
    port: int


@dataclass(frozen=True)
class HttpTarget:
    server: ServerKey
    path: str


@dataclass(frozen=True)
class BlankTarget:
    pass


type URLTarget = DataTarget | FileTarget | HttpTarget | BlankTarget
