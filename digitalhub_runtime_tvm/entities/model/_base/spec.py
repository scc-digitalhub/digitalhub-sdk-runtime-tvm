# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import ModelSpec

from digitalhub_runtime_tvm.entities.model._base.models import TensorSpec


class ModelSpecTvmSource(ModelSpec):
    """Specifications of a source model that TVM builds."""

    inputs: list[TensorSpec] | None = None
    outputs: list[TensorSpec] | None = None


class ModelSpecTvm(ModelSpec):
    """Specifications of a model produced by TVM."""

    entry: str | None = None
    inputs: list[TensorSpec] | None = None
    outputs: list[TensorSpec] | None = None
