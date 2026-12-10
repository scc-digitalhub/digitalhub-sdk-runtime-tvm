# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub.plugins import (
    Action,
    CrudPlugin,
    ExecFamily,
    ExecutableActions,
    FunctionDef,
    ModelDef,
    RunDef,
    ServeRun,
    TaskDef,
)

from digitalhub_runtime_tvm.entities._commons.enums import Actions, EntityKinds
from digitalhub_runtime_tvm.entities.function.tvm.entity import FunctionTvm
from digitalhub_runtime_tvm.entities.function.tvm.spec import FunctionSpecTvm
from digitalhub_runtime_tvm.entities.model.onnx.crud import log_onnx, register_onnx
from digitalhub_runtime_tvm.entities.model.onnx.spec import ModelSpecOnnx
from digitalhub_runtime_tvm.entities.model.tflite.crud import log_tflite, register_tflite
from digitalhub_runtime_tvm.entities.model.tflite.spec import ModelSpecTflite
from digitalhub_runtime_tvm.entities.model.tvm_ir.crud import log_tvm_ir, register_tvm_ir
from digitalhub_runtime_tvm.entities.model.tvm_ir.spec import ModelSpecTvmIr
from digitalhub_runtime_tvm.entities.model.tvm_so.crud import log_tvm_so, register_tvm_so
from digitalhub_runtime_tvm.entities.model.tvm_so.spec import ModelSpecTvmSo
from digitalhub_runtime_tvm.entities.run.build.spec import RunSpecTvmRunBuild
from digitalhub_runtime_tvm.entities.run.compile.spec import RunSpecTvmRunCompile
from digitalhub_runtime_tvm.entities.run.serve.spec import RunSpecTvmRunServe
from digitalhub_runtime_tvm.entities.task.build.spec import TaskSpecTvmBuild
from digitalhub_runtime_tvm.entities.task.compile.spec import TaskSpecTvmCompile
from digitalhub_runtime_tvm.entities.task.serve.spec import TaskSpecTvmServe

# Imported on first use: the entities register even when the runtime cannot be
# imported, and the import error is reported when a run executes locally.
RUNTIME_TVM_BUILDER = "digitalhub_runtime_tvm.runtimes.builder:RuntimeTvmBuilder"

tvm = ExecFamily(
    executable=FunctionDef(EntityKinds.FUNCTION_TVM, FunctionSpecTvm, entity=FunctionTvm),
    actions={
        ExecutableActions.BUILD: Action(
            task=TaskDef(EntityKinds.TASK_TVM_BUILD, TaskSpecTvmBuild),
            run=RunDef(EntityKinds.RUN_TVM_BUILD, RunSpecTvmRunBuild),
        ),
        Actions.COMPILE: Action(
            task=TaskDef(EntityKinds.TASK_TVM_COMPILE, TaskSpecTvmCompile),
            run=RunDef(EntityKinds.RUN_TVM_COMPILE, RunSpecTvmRunCompile),
        ),
        ExecutableActions.SERVE: Action(
            task=TaskDef(EntityKinds.TASK_TVM_SERVE, TaskSpecTvmServe),
            run=RunDef(EntityKinds.RUN_TVM_SERVE, RunSpecTvmRunServe, entity=ServeRun),
        ),
    },
    runtime_builder=RUNTIME_TVM_BUILDER,
)

_models = (
    ModelDef(EntityKinds.MODEL_ONNX, ModelSpecOnnx, shortcuts=(CrudPlugin(log_onnx), CrudPlugin(register_onnx))),
    ModelDef(
        EntityKinds.MODEL_TFLITE, ModelSpecTflite, shortcuts=(CrudPlugin(log_tflite), CrudPlugin(register_tflite))
    ),
    ModelDef(EntityKinds.MODEL_TVM_IR, ModelSpecTvmIr, shortcuts=(CrudPlugin(log_tvm_ir), CrudPlugin(register_tvm_ir))),
    ModelDef(EntityKinds.MODEL_TVM_SO, ModelSpecTvmSo, shortcuts=(CrudPlugin(log_tvm_so), CrudPlugin(register_tvm_so))),
)

entity_plugins = (
    *(definition.plugin() for definition in _models),
    *tvm.plugins(),
)
