# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub_runtime_tvm.entities.model._base.spec import ModelSpecTvm


class ModelSpecTvmSo(ModelSpecTvm):
    """Compiled TVM model specifications."""

    target: str | None = None
    opt_level: int | None = None
    manifest: dict | None = None
