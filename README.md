# DigitalHub SDK Runtime TVM

[![license](https://img.shields.io/badge/license-Apache%202.0-blue)](https://github.com/scc-digitalhub/digitalhub-sdk-runtime-tvm/blob/main/LICENSE) ![GitHub Release](https://img.shields.io/github/v/release/scc-digitalhub/digitalhub-sdk-runtime-tvm)
![Status](https://img.shields.io/badge/status-stable-gold)

The TVM extension for the [DigitalHub SDK](https://github.com/scc-digitalhub/digitalhub-sdk)
creates Functions and Runs for ONNX/TFLite import, CPU/CUDA compilation and Go/Rust serving
through CORE. Compilation runs on Kubernetes; this package is the client.

See the [TVM SDK reference](https://scc-digitalhub.github.io/docs/0.16/sdk/reference/runtimes/tvm/overview/)
for all action parameters and examples.

## Quick start

To install the Digitalhub SDK Runtime Tvm, you can use pip:

```bash
pip install digitalhub-runtime-tvm
```

## TVM run options (CORE 0.16)

Use this extension with CORE 0.16's Run specs:

| Object      | Settings                                                                                    |
| ----------- | ------------------------------------------------------------------------------------------- |
| Function    | Source `model`, `format`; generated `ir_model` reference                                       |
| Task        | `function`, `resources`, `profile`, `envs`, `secrets`, `volumes`                            |
| Build Run   | `image` and ONNX conversion options                                                         |
| Compile Run | `ir_model_path`, `target_architecture` or `target`, `tag`, `image`, `optimization`, `tuning`   |
| Serve Run   | `target_architecture`, `so_model_path`, `served_name`, `image`, `replicas`, `workers`, `service_type`, `service_name` |

Pass TVM options to each Run; old Task options and previous Runs do not provide
defaults. Common Task settings can be overridden for one Run.

```python
import digitalhub as dh

project = dh.get_or_create_project("my-project")
model = project.log_onnx(name="xinet", source="model.onnx")
function = project.new_function(name="xinet", kind="tvm", model=model.key)
built = function.run("build", sort_onnx=True, simplify=True, wait=True)
compiled = function.compile_from(
    built,
    target_architecture="amd64",
    resources={"cpu": "4", "mem": "8Gi"},
    optimization={"opt_level": 3, "exec_mode": "bytecode", "benchmark_runs": 10},
    tuning={"tuning_mode": "off"},
    wait=True,
)
function.serve_from(
    compiled,
    served_name="xinet",
    workers=1,
    resources={"cpu": "4", "mem": "2Gi"},
)
```

For older Runs, `model_path` is read as `ir_model_path` on Compile and
as `so_model_path` on Serve. New requests should use the phase-specific name.

Build options include `image`, `sort_onnx`, `simplify`, `target_opset`, `opset_override`,
`strict_shape_inference`, `data_prop`, `keep_params_in_input` and `sanitize_input_names`.

`sort_onnx` defaults to `False` in the builder. Set it to `True` to order nodes by their
dependencies. It is independent of `simplify`. With sorting disabled, ONNX validation
remains enabled and rejects unordered graphs. The source ONNX Model is preserved;
the build publishes the converted TVM IR rather than a separate sorted ONNX Model.

Compile accepts `ir_model_path` to override `function.spec.ir_model`.
When you omit `so_model_path`, CORE selects a compiled Model when Serve starts.
It uses the Function's current IR and the serving target from the profile or
`target_architecture`. Among successful, compatible Compiles with a ready Model,
CORE chooses the most recently requested one.

The console summary shows the request before CORE makes this choice.
The `model` field identifies the original ONNX or TFLite source. Check
`run.spec.so_model_path` after startup to see which compiled Model CORE selected.
To choose the version yourself, set `so_model_path` to a versioned `tvm-so` key
from the Compile Run's `status.outputs.compiled_so`. The Serve Run keeps that key
for its lifetime.

Other serve options are `served_name`, `image`,
`replicas`, `workers`, `service_type` and `service_name`.

Compile options are serialized in `optimization` and `tuning` groups, as in CORE.
Flat keyword arguments such as `opt_level=3` and `tuning_mode="off"` are also accepted;
explicit grouped values take precedence. Omitted values use CORE defaults.

Serve requires at least one replica on new Runs. The SDK can also read a historical
Run saved with zero replicas.

Use `function.run("serve", profile="local-amd64")` when that profile supplies a
serving target. With a placement-only profile, add `target_architecture="amd64"`.
To reuse a particular completed Compile, call
`function.serve_from(compile_run, profile="local-amd64")`. Profile names depend
on your deployment.

### CPU profiles and explicit targets

`profile` chooses platform scheduling/resources, such as a Raspberry Pi node;
it does not choose the generated code's architecture.

`target_architecture` is a profile name configured by CORE in `runtime-tvm.yaml`,
not a fixed SDK enumeration. The console lists the configured profiles. CORE validates
names and resolves any configured aliases.

For a one-off CPU configuration, omit `target_architecture` (or set it to `auto`)
and pass a standard TVM target object instead. The separate `profile` parameter
can still select platform scheduling and resources:

```python
function.run(
    "compile",
    target={"kind": "llvm", "mtriple": "aarch64-linux-gnu", "mcpu": "cortex-a72"},
    optimization={"cross_cc": "aarch64-linux-gnu-g++"},
    wait=True,
)
```

CORE checks explicit targets against the deployment's catalogue. An explicit
target accepts the auto preset and its configured aliases. A concrete preset
already defines its target. Optional
`optimization.cross_cc_options` takes separate compiler arguments, for example
`["--sysroot=/opt/sysroots/arm64"]`; that directory must exist in the compile image.
When selecting a preset, omit it to inherit the preset's arguments, or pass `[]`
to clear them. An explicit target does not inherit preset linker settings.
Use `image` when another toolchain is needed. The LLVM target above selects Linux
CPU compilation; CUDA needs the device and host configuration below.

`tuning_mode="off"` (the default) preserves but ignores all other tuning values.
`tune` requires `tuning_trials`; `apply` requires `tuning_model_path` and ignores search
settings. Local tuning ignores RPC fields; RPC tuning requires `rpc_tracker_host`,
`rpc_tracker_port` and `rpc_tracker_key`, and ignores the local runner timeout.
CORE also checks compatibility with the selected target, toolchain and Job resources.

| Target         | CPU profile                                                         |
| -------------- | ------------------------------------------------------------------- |
| `auto`         | Generic CPU of the compile node                                     |
| `amd64`        | Intel/AMD 64-bit, x86-64-v2                                         |
| `amd64_v3`     | Intel/AMD 64-bit, x86-64-v3 (AVX2)                                  |
| `amd64_native` | CPU of the AMD64 compile node; requires compatible serving hardware |
| `arm64`        | Generic ARM 64-bit (AArch64)                                        |
| `arm64_pi5`    | Raspberry Pi 5, Cortex-A76                                          |
| `arm32`        | ARM 32-bit, ARMv7 hard-float with NEON                              |

The aliases accepted by CORE (`cpu`, `llvm`, `x86`, `x86_v3`, `x86_native`, `armv7l`)
resolve to these profiles without rewriting the saved run. They do not enable
additional architectures.

### CUDA device and Linux host

An explicit CUDA target requires `arch` (for example `sm_87` or `sm_90a`) and a nested
`host` target with `kind="llvm"` and an explicit Linux GNU AMD64 or ARM64 `mtriple`.
Standard TVM options on both targets are preserved. As with an LLVM target, leave
`target_architecture` omitted or `auto` when supplying `target`.

```python
function.run(
    "compile",
    target={
        "kind": "cuda",
        "arch": "sm_87",
        "host": {"kind": "llvm", "mtriple": "aarch64-linux-gnu", "mcpu": "cortex-a78"},
    },
    image="your-registry/tvm-toolkit-cuda:your-tag",
    profile="jetson-orin",
    resources={"cpu": "4", "mem": "8Gi", "gpu": "1"},
    optimization={"cross_cc": "aarch64-linux-gnu-g++"},
    wait=True,
)
```

Use `x86_64-linux-gnu` for an AMD64 host. CORE also provides the
`target_architecture="jetson_orin_cuda"` preset for `sm_87` with an
`aarch64-linux-gnu` host. Omit `target` when selecting it. CORE selects the
compiler image from the target and the serve image from the compiled model.
An explicit `image` overrides either default. Select a Run profile compatible with the node.
For offline CUDA compilation set `optimization={"benchmark_runs": 0}` and
specify the destination GPU architecture and LLVM host in `target`. The toolkit selects the host linker
when cross-compiling. Use `optimization.cross_cc` to override it. Pass the completed Run to
`function.serve_from` with the GPU profile configured for the destination.

CUDA tuning requires explicit device limits from the real GPU profile:
`max_shared_memory_per_block`, `max_threads_per_block` and `thread_warp_size` in
`target`. Local tuning needs a visible GPU on a matching host; RPC tuning uses the
configured remote GPU. CPU cache flushing is unsupported for CUDA tuning.

Serving uses the compiled Model's target metadata to select the backend. Use the
same Serve Run options with a CUDA-capable serving image and a compatible visible
NVIDIA GPU/driver; there is no separate serve device option.

## Compare Go and Rust inference with ONNX Runtime

Build and compile the ONNX once, then call `serve_from` twice on the same Compile Run.
Use the default Go image for one service and the compatible Rust image as the other
Run's `image`. Use the same served name and compatible GPU profiles. From a client
with access to both endpoints, install `numpy onnxruntime requests` and run:

```sh
python examples/check_onnx_inference.py model.onnx inputs.npz "$GO_INFER_URL" "$RUST_INFER_URL"
```

The NPZ contains named FP32 inputs. The example checks each named FP32 output against
the CPU reference, including its shape and all values. Use `--atol` and `--rtol` for
model-specific tolerances. An ONNX model can expose FP32 inputs and outputs while
using FP16 weights and internal casts. If the check fails, compare the same compiled
model and input in the TVM Python VM to distinguish serving differences from
differences between TVM and the reference. The same check works on CPU endpoints.

## Development

The fixtures under `test/instances/` describe Function, Task, Run and Model schemas.
Keep them aligned with CORE when changing the SDK specs. CI checks serialization
and schema contracts against CORE `main` by default. Its manual `core_schema_ref`
input selects a specific revision for coordinated integration checks. Matching
exports must reach CORE `main` before the default CI checks can pass.

TVM-specific fields belong to Run specs, while Tasks carry common Kubernetes
settings. Align both repositories and all six TVM Task/Run schemas when integrating
upstream changes that placed TVM fields on Tasks. Deployment profile names are
validated against the server configuration; the SDK cannot enumerate them.

Both runtime validation and JSON Schema apply tuning constraints only to active
fields. CUDA tuning requires the three real device limits and rejects CPU cache
flushing. Integral CUDA numbers such as `32.0` normalize to integers; booleans,
strings, fractions and nonpositive limits are rejected. SDK profile strings are
trimmed and lowercased before serialization; schemas describe the serialized form.

See [Contributing](#contributing).

## Security Policy

The current release is the supported version. Security fixes are released together with all other fixes in each new release.

If you discover a security vulnerability in this project, please do not open a public issue.

Instead, report it privately by emailing us at digitalhub@fbk.eu. Include as much detail as possible to help us understand and address the issue quickly and responsibly.

## Contributing

To report a bug or request a feature, please first check the existing issues to avoid duplicates. If none exist, open a new issue with a clear title and a detailed description, including any steps to reproduce if it's a bug.

To contribute code, start by forking the repository. Clone your fork locally and create a new branch for your changes. Make sure your commits follow the [Conventional Commits v1.0](https://www.conventionalcommits.org/en/v1.0.0/) specification to keep history readable and consistent.

Once your changes are ready, push your branch to your fork and open a pull request against the main branch. Be sure to include a summary of what you changed and why. If your pull request addresses an issue, mention it in the description (e.g., “Closes #123”).

Please note that new contributors may be asked to sign a Contributor License Agreement (CLA) before their pull requests can be merged. This helps us ensure compliance with open source licensing standards.

We appreciate contributions and help in improving the project!

## Authors

This project is developed and maintained by **DSLab – Fondazione Bruno Kessler**, with contributions from the open source community. A complete list of contributors is available in the project’s commit history and pull requests.

For questions or inquiries, please contact: [digitalhub@fbk.eu](mailto:digitalhub@fbk.eu)

## Copyright and license

Copyright © 2025 DSLab – Fondazione Bruno Kessler and individual contributors.

This project is licensed under the Apache License, Version 2.0.
You may not use this file except in compliance with the License. Ownership of contributions remains with the original authors and is governed by the terms of the Apache 2.0 License, including the requirement to grant a license to the project.
