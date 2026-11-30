# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import typing

from digitalhub.entities.function.crud import new_function

from digitalhub_runtime_tvm.entities._commons.enums import EntityKinds
from digitalhub_runtime_tvm.entities._commons.models import TvmFormat

if typing.TYPE_CHECKING:
    from digitalhub_runtime_tvm.entities.function.tvm.entity import FunctionTvm


def new_function_tvm(
    project: str,
    name: str,
    model: str,
    format: TvmFormat | None = None,
    ir_model: str | None = None,
    so_model: str | None = None,
    uuid: str | None = None,
    version: str | None = None,
    description: str | None = None,
    labels: list[str] | None = None,
    embedded: bool = False,
) -> FunctionTvm:
    """
    Create a TVM function entity.

    The legacy so_model argument is ignored. Select the compiled Model with
    so_model_path on the serve Run.

    Examples
    --------
    Create a TVM function from a source Model, then run build, compile and serve:

    ```python
    import digitalhub as dh

    function = dh.new_function_tvm(
        project="my-project",
        name="resnet18",
        model="store://my-project/model/onnx/resnet18:123e4567-e89b-42d3-a456-426614174000",
    )
    ```
    """
    function = new_function(
        project=project,
        name=name,
        kind=EntityKinds.FUNCTION_TVM.value,
        uuid=uuid,
        version=version,
        description=description,
        labels=labels,
        embedded=embedded,
        model=model,
        format=format,
        ir_model=ir_model,
    )
    return typing.cast("FunctionTvm", function)
