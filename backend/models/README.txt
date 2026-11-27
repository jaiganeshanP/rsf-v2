Local Qwen model for RSF

The verified local artifact is Qwen2.5 1.5B Instruct, GGUF v3, Q4_K_M,
986048512 bytes, model context 32768. The runtime uses CPU inference with a
4096-token context by default. The Skillprint models folder recommends a
different 3B artifact. Confirm that any file you supply matches the API model
name before starting the runtime.

From the repository root, use the existing GGUF file or a symlink to its
Ollama cache blob. Reuse the node-llama-cpp 3.22.3 package installed in the
Skillprint reference project, or set NODE_LLAMA_CPP_PATH to its dist/index.js.

  LOCAL_GGUF_MODEL_PATH=/path/to/model.gguf node backend/scripts/local_qwen_server.mjs --warmup

Set AI_PROVIDER=local_gguf, LOCAL_GGUF_BASE_URL=http://127.0.0.1:11435/v1,
LOCAL_GGUF_MODEL=qwen2.5:1.5b and AI_FALLBACK_PROVIDER=off in the API
environment, then restart the API. The model server binds to loopback by default.
When running the API in a container, use an address it can reach.

Check model load at http://127.0.0.1:11435/health and verify inference through
the RSF /api/v1/ai/health endpoint.
