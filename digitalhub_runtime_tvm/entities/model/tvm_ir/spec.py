# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub_runtime_tvm.entities._commons.models import TvmFormat
from digitalhub_runtime_tvm.entities.model._base.spec import ModelSpecTvm


class ModelSpecTvmIr(ModelSpecTvm):
    """TVM Relax IR model specifications."""

    source_format: TvmFormat | None = None
    keep_params_in_input: bool | None = None
    sanitize_input_names: bool | None = None
