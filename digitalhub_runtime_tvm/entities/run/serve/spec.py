# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from pydantic import model_validator

from digitalhub_runtime_tvm.entities._mixin.execution.spec import TvmServeSpecMixin
from digitalhub_runtime_tvm.entities.run._base.spec import RunSpecTvmRun, normalize_model_path


class RunSpecTvmRunServe(RunSpecTvmRun, TvmServeSpecMixin):
    """
    Tvm serve run specifications.
    """

    @classmethod
    def from_dict(cls, obj: dict):
        # Older CORE versions persisted zero replicas on failed Serve runs.
        if type(obj.get("replicas")) is int and obj["replicas"] == 0:
            spec = super().from_dict({**obj, "replicas": None})
            return spec.model_copy(update={"replicas": 0})
        return super().from_dict(obj)

    @model_validator(mode="before")
    @classmethod
    def read_legacy_path(cls, data):
        return normalize_model_path(data, "so_model_path") if isinstance(data, dict) else data
