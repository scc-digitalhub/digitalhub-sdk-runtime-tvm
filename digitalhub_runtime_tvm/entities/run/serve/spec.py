# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub.plugins import CoreServiceType
from pydantic import Field

from digitalhub_runtime_tvm.entities.run._base.spec import RunSpecTvmRun


class RunSpecTvmRunServe(RunSpecTvmRun):
    """TVM serve run specifications."""

    _model_path_field = "so_model_path"

    # The shared SDK builder also accepts the field alias in keyword arguments.
    so_model_path: str | None = Field(
        default=None,
        alias="model_path",
        validation_alias="so_model_path",
        serialization_alias="so_model_path",
        pattern=r"^store://[^/]+/model/tvm-so/[^/:]+:[^/]+$",
    )
    target_architecture: str | None = None
    served_name: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9]([a-zA-Z0-9._-]*[a-zA-Z0-9])?$")
    image: str | None = None
    replicas: int | None = None
    workers: int | None = Field(default=None, ge=1)
    service_type: CoreServiceType | None = Field(default=None, json_schema_extra={"default": "ClusterIP"})
    service_name: str | None = None
