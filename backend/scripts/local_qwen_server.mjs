#!/usr/bin/env node
/**
 * Local OpenAI-compatible GGUF inference server wrapping node-llama-cpp.
 * Reuses the stakeholder-supplied Qwen2.5 1.5B Instruct Q4_K_M GGUF model
 * without duplicate downloads, enforcing single-slot concurrency, JSON schema /
 * JSON object GBNF grammar constraints, timeouts, and honest failure states.
 */

import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const BACKEND_DIR = path.resolve(__dirname, "..");

const HOST = process.env.LOCAL_GGUF_HOST || "127.0.0.1";
const PORT = Number(process.env.LOCAL_GGUF_PORT || 11435);
const MODEL_NAME = process.env.LOCAL_GGUF_MODEL_NAME || "qwen2.5:1.5b";
const CONTEXT_SIZE = Math.max(1024, Number(process.env.LOCAL_GGUF_CTX || 4096));
const WARMUP = process.argv.includes("--warmup") || process.env.LOCAL_GGUF_WARMUP === "1";

function findNodeLlamaCppEntry() {
  const candidates = [
    process.env.NODE_LLAMA_CPP_PATH,
    path.join(BACKEND_DIR, "node_modules", "node-llama-cpp", "dist", "index.js"),
    path.resolve(BACKEND_DIR, "..", "node_modules", "node-llama-cpp", "dist", "index.js"),
    path.resolve(os.homedir(), "Downloads", "role-skill-platform", "node_modules", "node-llama-cpp", "dist", "index.js"),
  ].filter(Boolean);
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) {
      return candidate;
    }
  }
  throw new Error(
    `node-llama-cpp runtime not found. Checked: ${candidates.join(", ")}`
  );
}

function findModelFile() {
  const envPath = process.env.LOCAL_GGUF_MODEL_PATH || process.env.AI_MODEL_PATH;
  if (envPath) return fs.realpathSync(envPath);

  const dirs = [
    path.join(BACKEND_DIR, "models"),
    path.resolve(os.homedir(), "Downloads", "role-skill-platform", "models"),
  ];
  for (const dir of dirs) {
    if (!fs.existsSync(dir)) continue;
    const files = fs
      .readdirSync(dir)
      .filter((f) => f.toLowerCase().endsWith(".gguf"))
      .map((f) => path.join(dir, f))
      .filter((file) => fs.existsSync(file) && fs.statSync(file).isFile());
    if (files.length > 0) {
      files.sort((a, b) => fs.statSync(b).size - fs.statSync(a).size);
      return files[0];
    }
  }

  // Fallback directly to Ollama manifest/blobs (zero duplicate copies)
  const manifestPath = path.join(
    os.homedir(),
    ".ollama",
    "models",
    "manifests",
    "registry.ollama.ai",
    "library",
    "qwen2.5",
    "1.5b"
  );
  if (fs.existsSync(manifestPath)) {
    try {
      const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
      const modelLayer = (manifest.layers || []).find((l) =>
        String(l.mediaType || "").includes("model")
      );
      if (modelLayer?.digest) {
        const blob = path.join(
          os.homedir(),
          ".ollama",
          "models",
          "blobs",
          String(modelLayer.digest).replace(":", "-")
        );
        if (fs.existsSync(blob)) return blob;
      }
    } catch {
      // fall through
    }
  }

  throw new Error("No local GGUF model file found.");
}

const entryPath = findNodeLlamaCppEntry();
const nlc = await import(pathToFileURL(entryPath).href);

let state = {
  llama: null,
  model: null,
  modelPath: null,
  info: null,
  loadingPromise: null,
  loadedAt: null,
  loadMs: null,
};

const configuredQueueSize = Number(process.env.LOCAL_GGUF_MAX_QUEUE || 4);
const maxQueueSize = Number.isSafeInteger(configuredQueueSize) && configuredQueueSize >= 0
  ? configuredQueueSize : 4;
let pendingRequests = 0;
let slotChain = Promise.resolve();
function withSlot(fn) {
  pendingRequests += 1;
  const prev = slotChain;
  let release;
  slotChain = new Promise((resolve) => {
    release = resolve;
  });
  return prev.then(fn).finally(() => {
    pendingRequests -= 1;
    release();
  });
}

async function ensureLoaded() {
  if (state.model) return state;
  if (!state.loadingPromise) {
    state.loadingPromise = (async () => {
      const t0 = Date.now();
      const modelPath = findModelFile();
      const resolvedPath = fs.realpathSync(modelPath);
      const ggufInfo = await nlc.readGgufFileInfo(resolvedPath);
      const llama = await nlc.getLlama({ gpu: false });
      const model = await llama.loadModel({ modelPath: resolvedPath });
      const general = ggufInfo?.metadata?.general || {};
      state.llama = llama;
      state.model = model;
      state.modelPath = resolvedPath;
      state.loadMs = Date.now() - t0;
      state.loadedAt = new Date().toISOString();
      state.info = {
        name: general.name || MODEL_NAME,
        architecture: general.architecture || "qwen2",
        size_label: general.size_label || "1.5B",
        file_type: general.file_type ?? 15,
        quantization: Number(general.file_type) === 15 ? "Q4_K_M" : `GGUF(${general.file_type})`,
        context_length: ggufInfo?.metadata?.llama?.context_length || ggufInfo?.metadata?.qwen2?.context_length || 32768,
        bytes: fs.statSync(resolvedPath).size,
      };
      console.log(
        `[local_qwen_server] Loaded ${state.info.name} (${state.info.quantization}) in ${state.loadMs}ms from ${resolvedPath}`
      );
      return state;
    })().catch((err) => {
      state.loadingPromise = null;
      throw err;
    });
  }
  return state.loadingPromise;
}

function readJsonBody(req, limitBytes = 2_000_000) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > limitBytes) {
        reject(new Error("Request body too large"));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      try {
        resolve(JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}"));
      } catch (err) {
        reject(err);
      }
    });
    req.on("error", reject);
  });
}

function sendJson(res, statusCode, payload) {
  if (res.destroyed || res.writableEnded) return;
  const body = JSON.stringify(payload);
  res.writeHead(statusCode, {
    "Content-Type": "application/json",
    "Content-Length": Buffer.byteLength(body),
  });
  res.end(body);
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url || "/", `http://${req.headers.host || HOST}`);
  try {
    if (req.method === "GET" && (url.pathname === "/health" || url.pathname === "/")) {
      let modelPath = state.modelPath;
      if (!modelPath) {
        try {
          modelPath = fs.realpathSync(findModelFile());
        } catch {
          modelPath = null;
        }
      }
      return sendJson(res, 200, {
        status: state.model ? "ok" : "ready_lazy",
        provider: "local_gguf",
        model: MODEL_NAME,
        loaded: Boolean(state.model),
        model_path: modelPath,
        load_ms: state.loadMs,
        metadata: state.info,
      });
    }

    if (req.method === "GET" && (url.pathname === "/v1/models" || url.pathname === "/api/tags")) {
      const mPath = state.modelPath || findModelFile();
      return sendJson(res, 200, {
        object: "list",
        data: [
          {
            id: MODEL_NAME,
            object: "model",
            owned_by: "local_gguf",
            path: fs.realpathSync(mPath),
            quantization: state.info?.quantization || "Q4_K_M",
          },
        ],
        models: [
          {
            name: MODEL_NAME,
            model: MODEL_NAME,
            details: { family: "qwen2", parameter_size: "1.5B", quantization_level: "Q4_K_M" },
          },
        ],
      });
    }

    if (req.method === "POST" && url.pathname === "/v1/chat/completions") {
      const body = await readJsonBody(req);
      if (body.model && body.model !== MODEL_NAME) {
        return sendJson(res, 404, { error: { message: "Requested model is not served by this runtime" } });
      }
      const messages = Array.isArray(body.messages) ? body.messages : [];
      if (messages.length === 0) {
        return sendJson(res, 400, { error: { message: "messages must be a non-empty array" } });
      }
      const maxTokens = Math.min(2048, Math.max(8, Number(body.max_tokens || 512)));
      const temperature = Number.isFinite(Number(body.temperature)) ? Number(body.temperature) : 0.2;
      const timeoutMs = Math.min(180000, Math.max(1000, Number(body.timeout_ms || process.env.AI_TIMEOUT_MS || 90000)));
      const responseFormat = body.response_format || null;

      const systemParts = messages
        .filter((m) => m?.role === "system")
        .map((m) => String(m.content || ""));
      const userParts = messages
        .filter((m) => m?.role !== "system")
        .map((m) => `${m?.role === "assistant" ? "Assistant: " : ""}${String(m?.content || "")}`);

      const systemPrompt = systemParts.join("\n").trim() || undefined;
      const userPrompt = userParts.join("\n").trim();

      if (pendingRequests > maxQueueSize) {
        return sendJson(res, 429, {
          error: { message: "Local inference queue is full", type: "queue_full" },
        });
      }

      const ac = new AbortController();
      const timeoutError = new Error("Inference timeout");
      timeoutError.name = "TimeoutError";
      const timer = setTimeout(() => {
        ac.abort(timeoutError);
        sendJson(res, 504, { error: { message: timeoutError.message, type: "timeout_error" } });
      }, timeoutMs);
      res.on("close", () => {
        if (!res.writableEnded) ac.abort(new Error("Client disconnected"));
      });

      const result = await withSlot(async () => {
        ac.signal.throwIfAborted();
        const loaded = await ensureLoaded();
        ac.signal.throwIfAborted();
        const context = await loaded.model.createContext({
          contextSize: Math.min(CONTEXT_SIZE, Number(loaded.info?.context_length || CONTEXT_SIZE)),
        });
        try {
          const session = new nlc.LlamaChatSession({
            contextSequence: context.getSequence(),
            systemPrompt,
          });
          let grammar = undefined;
          if (responseFormat?.type === "json_schema" && responseFormat?.json_schema?.schema) {
            grammar = await loaded.llama.createGrammarForJsonSchema(responseFormat.json_schema.schema);
          } else if (responseFormat?.type === "json_object") {
            grammar = await loaded.llama.getGrammarFor("json");
          }

          ac.signal.throwIfAborted();
          const t0 = Date.now();
          const content = await session.prompt(userPrompt, {
            grammar,
            temperature,
            maxTokens,
            signal: ac.signal,
            stopOnAbortSignal: true,
          });
          ac.signal.throwIfAborted();
          return {
            content,
            latency_ms: Date.now() - t0,
          };
        } finally {
          await context.dispose();
        }
      }).finally(() => clearTimeout(timer));

      return sendJson(res, 200, {
        id: `chatcmpl-local-${Date.now()}`,
        object: "chat.completion",
        created: Math.floor(Date.now() / 1000),
        model: MODEL_NAME,
        provider: "local_gguf",
        latency_ms: result.latency_ms,
        choices: [
          {
            index: 0,
            finish_reason: "stop",
            message: {
              role: "assistant",
              content: result.content,
            },
          },
        ],
      });
    }

    return sendJson(res, 404, { error: { message: `Not found: ${req.method} ${url.pathname}` } });
  } catch (err) {
    const isTimeout = err?.name === "TimeoutError" || String(err?.message || "").toLowerCase().includes("timeout");
    const statusCode = isTimeout ? 504 : 503;
    return sendJson(res, statusCode, {
      error: {
        message: err instanceof Error ? err.message : String(err),
        type: isTimeout ? "timeout_error" : "inference_error",
      },
    });
  }
});

for (const sig of ["SIGINT", "SIGTERM"]) {
  process.on(sig, async () => {
    try {
      server.close();
      if (state.model) await state.model.dispose();
    } catch {
      // ignore
    }
    process.exit(0);
  });
}

server.listen(PORT, HOST, () => {
  console.log(`[local_qwen_server] Listening on http://${HOST}:${PORT} (model=${MODEL_NAME})`);
  if (WARMUP) {
    ensureLoaded().catch((err) => {
      console.error("[local_qwen_server] Warmup load failed:", err);
    });
  }
});

