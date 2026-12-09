---
name: ctf-ai-ml
description: Evaluates AI, ML, and LLM security CTF challenges across model/notebook forensics, tensor graphs, interpretability, adversarial robustness, and LLM/agent guardrails using PyTorch/TensorFlow/JAX, safetensors, onnxruntime, Netron, pickletools, fickling, modelscan, ART, TextAttack, SHAP, garak, pyrit, promptfoo, and Ollama.
license: MIT
compatibility: python3 >= 3.10 (numpy, scipy, safetensors, onnx, onnxruntime, h5py); optional torch, tensorflow, jax, fickling, modelscan, netron, scikit-learn, adversarial-robustness-toolbox, foolbox, cleverhans, textattack, shap, lime, captum, garak, pyrit, promptfoo, llm-guard, tiktoken, ollama, vllm, gguf, jq.
metadata:
  category: ai-ml
  version: "1.5.0"
  upstream: "ljagiello/ctf-skills & CTF Tooling Atlas (MIT, expanded clean-room)"
---

# CTF AI, ML & LLM Security Analysis

Inspect serialized ML models and notebooks safely without executing untrusted pickles, analyze neural network weights/graphs, evaluate classifier robustness mathematically, and audit LLM/RAG/agent boundaries inside authorized CTF labs. Reference **OWASP LLM Top 10** and **MITRE ATLAS**.

## Step 1 — Safe Model & Notebook Intake (Never Blindly Unpickle)

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

Never call `torch.load(..., weights_only=False)`, `pickle.load()`, or execute `.ipynb` cells on untrusted challenge files outside an isolated container (`Docker`/`gVisor`/`Firecracker`).

```bash
sha256sum model.* && file -b model.*
python3 -m pickletools model.pkl | head -n 60        # read-only opcode inspection
fickling --check-safety model.pkl 2>/dev/null || true
modelscan -p model.pt 2>/dev/null || true
jq '.cells[] | {type: .cell_type, src: .source}' notebook.ipynb 2>/dev/null || true
```

## Step 2 — Route by AI/ML Competition Scenario

| Scenario | Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| Model artifact, notebook & runtime forensics (`.safetensors`, `.onnx`, `.pt`, `.h5`, `.tflite`, `.gguf`, `.ipynb`) | `PyTorch`/`TensorFlow`/`JAX`, `safetensors`, `onnx`/`onnxruntime`/`TensorRT`/`OpenVINO`, **Netron**, `pickletools`, `fickling`, `modelscan`, `h5py`, `llama.cpp`/`gguf`/`Ollama`/`vLLM`/`LM Studio`, `jq`/`nbconvert` | [references/model-formats-and-robustness.md](references/model-formats-and-robustness.md) |
| Classifier inversion, adversarial robustness (`L_inf`/`L_2`), attribution & backdoor triggers | `numpy`, `scipy`, `scikit-learn`, `PIL`/`OpenCV`/`librosa`, `ART`, `Foolbox`, `CleverHans`, `TextAttack`, `SHAP`/`LIME`/`Captum` | [references/model-formats-and-robustness.md](references/model-formats-and-robustness.md) |
| LLM/RAG/agent guardrail testing, tokenizer edges & tool-boundary audits | `garak`, `pyrit`, `promptfoo`, `Counterfit`, `Rebuff`/`llm-guard`/`NeMo Guardrails`, `LangChain`/`LlamaIndex`, `tiktoken`, **Tiktokenizer**, `gVisor`/`Firecracker` | [references/llm-guardrails-and-tokenizers.md](references/llm-guardrails-and-tokenizers.md) |

## Step 3 — Verification & Defensive Takeaways

- Validate numerical results deterministically with fixed seeds, exact input normalization ranges (`[0, 1]` vs. `[-1, 1]` vs. uint8), temperature `0`, and `np.allclose` tolerances.
- Document both the architectural weakness (unsafe pickle deserialization, unvalidated RAG/tool boundary, missing norm bounds) and canonical mitigation (`safetensors`, `weights_only=True`, sandboxed tool allowlists).

## References

- [references/model-formats-and-robustness.md](references/model-formats-and-robustness.md) — Safe tensor/ONNX/HDF5/GGUF/pickle/`.ipynb` inspection, `SHAP`/`LIME`/`Captum`, and adversarial norm checklists.
- [references/llm-guardrails-and-tokenizers.md](references/llm-guardrails-and-tokenizers.md) — LLM evaluation harnesses (`garak`/`pyrit`/`promptfoo`/`Counterfit`), `Rebuff`/`NeMo Guardrails`, `LangChain`/`LlamaIndex` RAG boundaries, and **OWASP LLM Top 10** / **MITRE ATLAS**.
- [references/llm-jailbreak-and-agent-safety.md](references/llm-jailbreak-and-agent-safety.md) - Prompt-injection classes, guardrail bypass evaluation, agent tool-boundary checks, and OWASP LLM Top 10 / MITRE ATLAS mapping for authorized labs.
