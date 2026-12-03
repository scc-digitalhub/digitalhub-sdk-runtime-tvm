# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from digitalhub.plugins import ExecutableBuildMixin, Function

from digitalhub_runtime_tvm.entities.function.tvm.spec import FunctionSpecTvm

if TYPE_CHECKING:
    from digitalhub.plugins import Run


def _model_output(run: Run, action: str, output: str, kind: str) -> str:
    if run.kind != f"tvm+{action}:run" or run.status.state != "COMPLETED":
        raise ValueError(f"Expected a completed TVM {action} Run")
    key = (run.status.to_dict().get("outputs") or {}).get(output)
    if not isinstance(key, str) or not re.fullmatch(rf"store://[^/]+/model/{kind}/[^/:]+:[^/]+", key):
        raise ValueError(f"Run output {output} must identify a versioned {kind} model")
    return key


class FunctionTvm(ExecutableBuildMixin, Function[FunctionSpecTvm]):
    def compile_from(self, build: Run, **kwargs) -> Run:
        """Compile the IR published by a completed Build Run."""
        key = _model_output(build, "build", "ir_module", "tvm-ir")
        return self.run("compile", ir_model_path=key, **kwargs)

    def serve_from(self, compile_run: Run, **kwargs) -> Run:
        """Serve the model published by a completed Compile Run."""
        key = _model_output(compile_run, "compile", "compiled_so", "tvm-so")
        return self.run("serve", so_model_path=key, **kwargs)
