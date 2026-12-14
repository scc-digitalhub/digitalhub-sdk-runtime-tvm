"""Compare the FP32 outputs of one or more TVM V2 services with ONNX Runtime."""

import argparse

import numpy as np
import onnxruntime as ort
import requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="Original ONNX file")
    parser.add_argument("inputs", help="NPZ archive with one FP32 array per ONNX input name")
    parser.add_argument("urls", nargs="+", help="Inference URLs ending in /v2/models/<name>/infer")
    parser.add_argument("--atol", type=float, default=1e-5)
    parser.add_argument("--rtol", type=float, default=1e-4)
    args = parser.parse_args()

    session = ort.InferenceSession(args.model, providers=["CPUExecutionProvider"])
    with np.load(args.inputs, allow_pickle=False) as archive:
        inputs = {field.name: archive[field.name] for field in session.get_inputs()}
    if any(array.dtype != np.float32 for array in inputs.values()):
        raise ValueError("This example expects FP32 inputs")
    payload = {"inputs": [
        {"name": name, "shape": list(array.shape), "datatype": "FP32", "data": array.ravel().tolist()}
        for name, array in inputs.items()
    ]}
    names = [field.name for field in session.get_outputs()]
    reference = session.run(names, inputs)
    failures = []
    for url in args.urls:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        outputs = response.json()["outputs"]
        if len(outputs) != len(names) or {out["name"] for out in outputs} != set(names):
            raise ValueError(f"{url}: unexpected output names")
        by_name = {out["name"]: out for out in outputs}
        for name, expected in zip(names, reference):
            out = by_name[name]
            if out["datatype"] != "FP32" or expected.dtype != np.float32 or tuple(out["shape"]) != expected.shape:
                raise ValueError(f"{url}: output {name} has unexpected dtype or shape")
            actual = np.asarray(out["data"], dtype=np.float32).reshape(expected.shape)
            close = np.isclose(actual, expected, rtol=args.rtol, atol=args.atol)
            if close.all():
                print(f"{url}: {name} {expected.shape} OK")
            else:
                delta = np.abs(actual[~close] - expected[~close])
                failures.append(f"{url}: {name}: {delta.size}/{expected.size} values outside tolerance, "
                                f"maximum absolute difference among them {delta.max():.6g}")
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
