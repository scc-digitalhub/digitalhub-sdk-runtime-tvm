# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

import json
import os
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema.validators import validator_for

from digitalhub_runtime_tvm.entities.run.compile.spec import RunSpecTvmRunCompile


@pytest.fixture(scope="module")
def compile_schema():
    root = Path(os.environ.get("TVM_CORE_SCHEMA_DIR", Path(__file__).parent / "instances" / "schemas"))
    path = root / "run" / "tvm+compile:run.json"
    if not path.exists():
        if os.environ.get("TVM_REQUIRE_CORE_SCHEMAS") == "1":
            pytest.fail(f"Required CORE schema export is missing: {path}")
        pytest.skip("CORE schema export is not available under test/instances/schemas")
    schema = json.loads(path.read_text())
    validator = validator_for(schema)
    validator.check_schema(schema)
    return validator(schema)


def cuda_target():
    return {
        "kind": "cuda",
        "arch": "sm_87",
        "host": {"kind": "llvm", "mtriple": "aarch64-linux-gnu"},
    }


def test_legacy_compile_snapshot_ignores_saved_function_model():
    snapshot = {
        "function": "tvm://test/function:1",
        "task": "tvm+compile://test/task",
        "so_model": "store://test/model/tvm-so/model:old",
    }
    expected = {"function": "tvm://test/function:1", "task": snapshot["task"], "inputs": {}}
    assert RunSpecTvmRunCompile.model_validate(snapshot).to_dict() == expected
    assert RunSpecTvmRunCompile(**snapshot).to_dict() == expected
    assert "so_model" in snapshot


def test_cuda_compile_round_trip_preserves_target_options_and_job_settings(compile_schema):
    target = cuda_target()
    target.update(
        {
            "max_threads_per_block": 1024,
            "max_shared_memory_per_block": 49152,
            "thread_warp_size": 32,
            "keys": ["cuda", "gpu"],
            "libs": ["cublas"],
        }
    )
    target["host"].update(
        {
            "mcpu": "cortex-a78",
            "mattr": ["+neon"],
            "mfloat-abi": "hard",
            "num-cores": 6,
            "keys": ["arm_cpu", "cpu"],
            "opt-level": 3,
        }
    )
    options = {
        "task": "tvm+compile://test/task",
        "function": "tvm://test/function:1",
        "target": target,
        "image": "example/tvm-cuda:custom",
        "resources": {"cpu": "6", "mem": "8Gi", "gpu": "1"},
        "profile": "jetson-orin",
        "envs": [{"name": "TVM_LOG_LEVEL", "value": "INFO"}],
        "optimization": {"cross_cc": "aarch64-linux-gnu-g++", "cross_cc_options": ["--sysroot=/opt/arm64"]},
        "tuning": {"tuning_mode": "off"},
    }
    original = deepcopy(options)
    spec = RunSpecTvmRunCompile(**options).to_dict()
    assert spec == {**original, "inputs": {}}
    assert RunSpecTvmRunCompile.model_validate(spec).to_dict() == spec
    assert RunSpecTvmRunCompile(**spec).to_dict() == spec
    assert options == original
    compile_schema.validate(spec)


@pytest.mark.parametrize("arch", ["sm_75", "sm_87", "sm_90a", "sm_100f"])
@pytest.mark.parametrize(
    "triple",
    [
        "x86_64-linux-gnu",
        "x86_64-pc-linux-gnu",
        "amd64-unknown-linux-gnu",
        "aarch64-linux-gnu",
        "aarch64-unknown-linux-gnu",
        "arm64-linux-gnu",
    ],
)
def test_supported_cuda_devices_and_hosts_are_sent_unchanged(arch, triple, compile_schema):
    target = cuda_target()
    target["arch"] = arch
    target["host"]["mtriple"] = triple
    spec = RunSpecTvmRunCompile(
        task="tvm+compile://test/task", function="tvm://test/function:1", target=target
    ).to_dict()
    assert spec["target"] == target
    compile_schema.validate(spec)


@pytest.mark.parametrize("target", [{"kind": "llvm"}, cuda_target()])
@pytest.mark.parametrize("alias", [" AUTO ", "site_cpu_alias"])
def test_explicit_target_alias_is_resolved_by_core(target, alias):
    spec = RunSpecTvmRunCompile(
        function="tvm://test/function:1", task="tvm+compile://test/task", target=target, target_architecture=alias
    ).to_dict()
    assert spec["target_architecture"] == alias
    assert spec["target"] == target


@pytest.mark.parametrize("target", [None, {}, {"kind": "llvm"}, {"kind": "llvm", "mcpu": "native", "libs": ["m"]}])
def test_cpu_targets_keep_optional_triples_and_existing_options(target, compile_schema):
    options = {"task": "tvm+compile://test/task", "function": "tvm://test/function:1"}
    if target is not None:
        options["target"] = target
    spec = RunSpecTvmRunCompile(**options).to_dict()
    assert spec == {**options, "inputs": {}}
    compile_schema.validate(spec)


def test_configured_profile_names_remain_open_and_compile_defaults_are_not_invented():
    options = {
        "function": "tvm://test/function:1",
        "task": "tvm+compile://test/task",
        "target_architecture": "  JETSON_ORIN_CUDA  ",
    }
    assert RunSpecTvmRunCompile(**options).to_dict() == {
        "function": "tvm://test/function:1",
        "task": options["task"],
        "inputs": {},
        "target_architecture": "  JETSON_ORIN_CUDA  ",
    }
    assert RunSpecTvmRunCompile(function="tvm://test/function:1", task=options["task"]).to_dict() == {
        "function": "tvm://test/function:1",
        "task": options["task"],
        "inputs": {},
    }


@pytest.mark.parametrize("profile", ["auto", "cpu", "llvm"])
def test_explicit_target_accepts_auto_aliases(profile, compile_schema):
    spec = RunSpecTvmRunCompile(
        task="tvm+compile://test/task",
        function="tvm://test/function:1",
        target=cuda_target(),
        target_architecture=profile,
    ).to_dict()
    compile_schema.validate(spec)


@pytest.mark.parametrize("mode", ["off", "apply"])
def test_inactive_tuning_values_survive_the_core_schema(mode, compile_schema):
    tuning = {
        "tuning_mode": mode,
        "tuning_trials": "dormant",
        "rpc_tracker_port": -1,
        "tuning_model_path": "s3://test/database",
    }
    spec = RunSpecTvmRunCompile(
        task="tvm+compile://test/task", function="tvm://test/function:1", tuning=tuning
    ).to_dict()
    assert spec["tuning"] == tuning
    compile_schema.validate(spec)


def test_integral_cuda_numbers_are_sent_unchanged(compile_schema):
    target = cuda_target()
    target["thread_warp_size"] = 32.0
    target["host"]["num-cores"] = 4.0
    spec = RunSpecTvmRunCompile(
        task="tvm+compile://test/task", function="tvm://test/function:1", target=target
    ).to_dict()
    assert spec["target"] == target
    assert type(spec["target"]["thread_warp_size"]) is float
    compile_schema.validate(spec)


def test_targets_and_tuning_are_validated_by_core():
    options = {
        "task": "tvm+compile://test/task",
        "function": "tvm://test/function:1",
        "target_architecture": " AMD64 ",
        "target": {"kind": "opencl", "host": {"num-cores": 0}},
        "tuning": {"tuning_mode": "tune", "tuning_runner": "rpc"},
    }
    assert RunSpecTvmRunCompile(**options).to_dict() == {**options, "inputs": {}}


def test_the_sdk_schema_of_compile_leaves_the_rules_to_core():
    schema = RunSpecTvmRunCompile.model_json_schema()

    assert "allOf" not in schema
    assert schema["properties"]["target"]["anyOf"][0] == {"type": "object", "additionalProperties": True}
