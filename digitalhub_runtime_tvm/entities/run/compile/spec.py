# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from pydantic import Field

from digitalhub_runtime_tvm.entities.run._base.spec import RunSpecTvmRun


class RunSpecTvmRunCompile(RunSpecTvmRun):
    """TVM compile run specifications."""

    _model_path_field = "ir_model_path"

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
