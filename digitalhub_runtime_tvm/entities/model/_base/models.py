# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import SectionModel


class TensorSpec(SectionModel):
    """Input or output tensor of a model."""

    name: str | None = None
    dtype: str | None = None
    shape: list[int] | None = None
    scale: list[float] | None = None
    zero_point: list[int] | None = None
    quantized_dimension: int | None = None
