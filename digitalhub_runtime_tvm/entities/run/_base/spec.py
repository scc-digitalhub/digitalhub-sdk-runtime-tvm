# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from typing import ClassVar

from digitalhub.plugins import RunSpecFunction
from pydantic import Field, field_validator, model_validator

from digitalhub_runtime_tvm.entities._commons.models import TvmFormat


class RunSpecTvmRun(RunSpecFunction):
    """TVM run specifications."""

    _model_path_field: ClassVar[str | None] = None

    model: str | None = None
    inputs: dict[str, str] = Field(default_factory=dict)
    format: TvmFormat | None = Field(default=None, json_schema_extra={"default": "auto"})
    ir_model: str | None = None

    @model_validator(mode="before")
    @classmethod
    def read_legacy_fields(cls, data):
        if not isinstance(data, dict):
            return data
        data = dict(data)
        data.pop("so_model", None)
        field = cls._model_path_field
        if field and "model_path" in data:
            previous = data.pop("model_path")
            if field in data and data[field] != previous:
                raise ValueError(f"Conflicting values for model_path and {field}")
            data[field] = previous
        return data

    @field_validator("inputs", mode="before")
    @classmethod
    def default_inputs(cls, value):
        return {} if value is None else value
