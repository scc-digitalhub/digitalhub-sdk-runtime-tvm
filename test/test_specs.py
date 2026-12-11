# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

import pytest
from digitalhub.factory.registry import registry
from digitalhub.plugins import build_spec
from pydantic import ValidationError

from digitalhub_runtime_tvm.entities._commons.enums import EntityKinds
from digitalhub_runtime_tvm.entities.function.tvm.spec import FunctionSpecTvm
from digitalhub_runtime_tvm.entities.model._base.models import TensorSpec
from digitalhub_runtime_tvm.entities.model.onnx.spec import ModelSpecOnnx
from digitalhub_runtime_tvm.entities.run.build.spec import RunSpecTvmRunBuild
from digitalhub_runtime_tvm.entities.run.compile.spec import RunSpecTvmRunCompile
from digitalhub_runtime_tvm.entities.task.spec import TaskSpecTvm


def test_a_tvm_run_cannot_run_locally():
    with pytest.raises(TypeError, match="local_execution"):
        build_spec(RunSpecTvmRunBuild, function="function", task="tvm+build://task", local_execution=True)


@pytest.mark.parametrize(
    ("kind", "options"),
    [
        (EntityKinds.RUN_TVM_BUILD, {}),
        (EntityKinds.RUN_TVM_COMPILE, {"ir_model_path": "store://test/model/tvm-ir/model:v1"}),
        (EntityKinds.RUN_TVM_SERVE, {"so_model_path": "store://test/model/tvm-so/model:v1"}),
    ],
)
def test_a_stored_tvm_run_with_the_local_execution_flag_is_read_and_runs_in_core(kind, options):
    spec = {"function": "tvm://test/function:1", "task": "tvm+x://test/task", "local_execution": False, **options}
    run = registry.get_entity_builder(kind.value).from_dict(
        {"kind": kind.value, "project": "project", "id": "run-id", "metadata": {}, "spec": spec, "status": {}}
    )

    assert run.local_execution() is False
    assert run.spec.to_dict() == {**spec, "inputs": {}}


def test_tvm_function_and_model_specs_use_typed_fields():
    function = build_spec(FunctionSpecTvm, model="store://project/model/onnx/input:v1", format="onnx")
    model = build_spec(
        ModelSpecOnnx,
        path="store://project/model/onnx/input:v1",
        inputs=[{"name": "features", "dtype": "float32", "shape": [1, 4]}],
        opset=17,
    )

    assert function.model == "store://project/model/onnx/input:v1"
    assert function.format == "onnx"
    assert isinstance(model.inputs[0], TensorSpec)
    assert model.inputs[0].shape == [1, 4]

    with pytest.raises(ValidationError):
        build_spec(ModelSpecOnnx, path="model", opset=0)


def test_tvm_compile_options_belong_to_the_run():
    historical = {"function": "function", "opt_level": 3, "tuning_trials": 1}
    task = TaskSpecTvm.from_dict(historical)
    assert task.function == "function"
    assert "opt_level" not in task.to_dict()
    assert historical["opt_level"] == 3

    with pytest.raises(TypeError, match="opt_level"):
        build_spec(TaskSpecTvm, **historical)


def test_compile_options_go_to_core_as_given():
    options = {"optimization": {"opt_level": 9, "unknown_option": True}, "tuning": {"tuning_mode": "tune"}}
    run = build_spec(RunSpecTvmRunCompile, function="function", task="tvm+compile://task", **options)

    assert run.to_dict() == {"function": "function", "task": "tvm+compile://task", "inputs": {}, **options}


def test_compile_options_are_passed_in_their_groups():
    with pytest.raises(TypeError, match="opt_level, tuning_mode"):
        build_spec(RunSpecTvmRunCompile, function="function", task="tvm+compile://task", opt_level=3, tuning_mode="off")


def test_a_compile_run_with_a_field_unknown_to_the_sdk_is_read():
    spec = RunSpecTvmRunCompile.from_dict({"function": "function", "task": "tvm+compile://task", "new_core_field": 1})

    assert spec.to_dict()["new_core_field"] == 1


def test_tvm_build_run_keeps_documented_run_options():
    run = build_spec(
        RunSpecTvmRunBuild,
        function="function",
        task="tvm+build://task",
        simplify=True,
        target_opset=18,
    )

    assert run.simplify is True
    assert run.target_opset == 18
