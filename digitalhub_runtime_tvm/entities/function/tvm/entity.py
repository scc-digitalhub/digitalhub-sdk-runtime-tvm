# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import ExecutableBuildMixin, Function

from digitalhub_runtime_tvm.entities.function.tvm.spec import FunctionSpecTvm


class FunctionTvm(ExecutableBuildMixin, Function[FunctionSpecTvm]):
    """
    FunctionTvm class.
    """
