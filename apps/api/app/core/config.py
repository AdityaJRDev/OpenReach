from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    api_host: Literal["127.0.0.1"] = "127.0.0.1"
    api_port: int = Field(default=8765, ge=1024, le=65535)
    web_host: Literal["127.0.0.1"] = "127.0.0.1"
    web_port: int = Field(default=3000, ge=1024, le=65535)
    mode: Literal["local", "development"] = "local"
    data_dir: Path = Path("data")
    busy_timeout_ms: int = Field(default=3000, ge=100, le=10000)

    @model_validator(mode="after")
    def validate_local(self) -> Self:
        if self.web_port == self.api_port:
            raise ValueError("Ports must be distinct")
        if (self.data_dir.anchor.startswith("\\\\") or self.directory.anchor.startswith("\\\\")
                or self.directory == ROOT or self.directory == self.directory.parent):
            raise ValueError("Use a dedicated local directory")
        return self

    @property
    def directory(self) -> Path:
        return (ROOT / self.data_dir).resolve()

    @property
    def authority(self) -> str:
        return f"{self.api_host}:{self.api_port}"

    @property
    def origin(self) -> str:
        if self.mode == "development":
            return f"http://{self.web_host}:{self.web_port}"
        return f"http://{self.authority}"

    @classmethod
    def from_env(cls) -> Self:
        import os

        return cls.model_validate({
            field: os.environ[key] for field in cls.model_fields
            if (key := "OPENREACH_" + field.upper()) in os.environ
        })
