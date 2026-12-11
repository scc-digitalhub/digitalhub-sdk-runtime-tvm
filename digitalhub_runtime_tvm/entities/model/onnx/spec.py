# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from pydantic import Field

from digitalhub_runtime_tvm.entities.model._base.spec import ModelSpecTvmSource


class ModelSpecOnnx(ModelSpecTvmSource):
    """ONNX model specifications."""

    opset: int | None = Field(default=None, ge=1)
