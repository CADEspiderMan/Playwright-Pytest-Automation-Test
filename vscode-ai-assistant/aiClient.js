const DEFAULT_TIMEOUT_MS = 60_000;

function getChatCompletionsUrl(baseUrl) {
  const trimmedBaseUrl = baseUrl.trim().replace(/\/+$/, "");
  if (!trimmedBaseUrl) {
    throw new Error("API 地址不能为空。");
  }

  return trimmedBaseUrl.endsWith("/chat/completions")
    ? trimmedBaseUrl
    : `${trimmedBaseUrl}/chat/completions`;
}

function buildInlineCompletionMessages({ language, prefix, suffix }) {
  return [
    {
      role: "system",
      content: "You are an inline code completion engine. Continue the user's code at the cursor. Return only the code to insert, with no markdown fences, explanation, or repeated text. Predict the next line or a short block (at most 8 lines). Preserve all necessary leading whitespace and newlines: the output is inserted literally at the cursor, after the existing prefix. Respect the language and nearby code style. Do not repeat the suffix. If no useful completion is possible, return an empty string."
    },
    {
      role: "user",
      content: `Language: ${language}\n\nCode before cursor:\n${prefix}\n\nCode after cursor:\n${suffix}\n\nReturn only the code that belongs at the cursor.`
    }
  ];
}

function extractInlineCompletionText(content) {
  let text = content;
  const fencedBlock = text.match(/^\s*```[^\r\n]*\r?\n([\s\S]*?)\r?\n```\s*$/);
  if (fencedBlock) {
    text = fencedBlock[1];
  }
  return text.trim() ? text.replace(/\s+$/, "") : "";
}

async function createChatCompletion({
  baseUrl,
  model,
  apiKey,
  messages,
  fetchImpl = globalThis.fetch,
  timeoutMs = DEFAULT_TIMEOUT_MS,
  signal
}) {
  if (typeof fetchImpl !== "function") {
    throw new Error("当前 VS Code 扩展宿主不支持 fetch，请升级 VS Code。");
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);
  const abortRequest = () => controller.abort();
  if (signal?.aborted) {
    controller.abort();
  } else {
    signal?.addEventListener("abort", abortRequest, { once: true });
  }

  try {
    const response = await fetchImpl(getChatCompletionsUrl(baseUrl), {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ model, messages }),
      signal: controller.signal
    });

    if (!response.ok) {
      const errorBody = (await response.text()).slice(0, 500);
      throw new Error(
        `AI 服务请求失败（HTTP ${response.status}）${errorBody ? `：${errorBody}` : ""}`
      );
    }

    let payload;
    try {
      payload = await response.json();
    } catch {
      throw new Error("AI 服务返回的内容不是有效 JSON。");
    }

    const content = payload?.choices?.[0]?.message?.content;
    if (typeof content !== "string" || !content.trim()) {
      throw new Error("AI 服务响应中没有有效的文本结果。");
    }

    return content;
  } catch (error) {
    if (error?.name === "AbortError") {
      throw new Error("AI 服务请求超时，请稍后重试或检查网络。");
    }
    throw error;
  } finally {
    clearTimeout(timeout);
    signal?.removeEventListener("abort", abortRequest);
  }
}

module.exports = {
  buildInlineCompletionMessages,
  createChatCompletion,
  extractInlineCompletionText,
  getChatCompletionsUrl
};
