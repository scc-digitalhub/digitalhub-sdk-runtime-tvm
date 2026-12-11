# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from pydantic import Field, model_validator

from digitalhub_runtime_tvm.entities.run._base.spec import RunSpecTvmRun, normalize_model_path


class RunSpecTvmRunCompile(RunSpecTvmRun):
    """TVM compile run specifications."""

    # The shared SDK builder also accepts the field alias in keyword arguments.
    ir_model_path: str | None = Field(
        default=None, alias="model_path", validation_alias="ir_model_path", serialization_alias="ir_model_path"
    )
    target_architecture: str | None = Field(default=None, json_schema_extra={"default": "auto"})
    target: dict | None = None
    optimization: dict | None = None
    tuning: dict | None = None
    tag: str | None = None
    image: str | None = None

    @model_validator(mode="before")
    @classmethod
    def read_legacy_path(cls, data):
        return normalize_model_path(data, "ir_model_path") if isinstance(data, dict) else data
