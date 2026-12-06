# Model Formats, Tensor Inspection & Robustness Evaluation

## Safe Inspection Matrix

| Format | Risk Level | Safe Inspection Method |
| :--- | :--- | :--- |
| `.safetensors` | Low (data-only) | Read 8-byte little-endian header length + UTF-8 JSON tensor map |
| `.onnx` | Low (protobuf graph) | `onnx.load()` + iterate `model.graph.node` and `initializer` |
| `.pt` / `.pth` | High if `weights_only=False` | Unzip archive + inspect `data.pkl` via `pickletools.genops()` (never `pickle.load`) |
| `.pkl` / `.joblib` | High (arbitrary code) | Static opcode inspection with `pickletools.dis` only |
| `.gguf` | Low (structured binary) | Inspect GGUF KV metadata header and tensor names |

## Evaluating Classifier & LLM Boundaries

- **Feature & weight inspection:** Check whether target classes or strings are encoded in unused embedding rows, quantization tables, or constant ONNX initializers.
- **Perturbation budgets:** Always verify the exact norm metric (`L_0`, `L_2`, `L_inf`), pixel range (`[0, 1]` vs. `[0, 255]`), and image quantization rounding (PNG uint8 round-trip) enforced by the verifier.
- **Guardrail verification:** Use structured evaluation harnesses (such as `garak` in authorized labs) to measure policy resilience and verify strict separation between control instructions and untrusted data.
