const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {
  buildInlineCompletionMessages,
  createChatCompletion,
  extractInlineCompletionText,
  getChatCompletionsUrl
} = require("../aiClient");

test("activates automatically after VS Code startup", () => {
  const manifest = JSON.parse(
    fs.readFileSync(path.join(__dirname, "..", "package.json"), "utf8")
  );

  assert.ok(manifest.activationEvents.includes("onStartupFinished"));
  assert.ok(
    manifest.contributes.commands.some(
      (command) => command.command === "pythonStudyAi.openAssistant"
    )
  );
});

test("builds the OpenAI-compatible chat completions URL", () => {
  assert.equal(
    getChatCompletionsUrl(" https://api.example.com/v1/// "),
    "https://api.example.com/v1/chat/completions"
  );
  assert.equal(
    getChatCompletionsUrl("https://api.example.com/v1/chat/completions"),
    "https://api.example.com/v1/chat/completions"
  );
});

test("builds an inline completion prompt with cursor context", () => {
  const messages = buildInlineCompletionMessages({
    language: "python",
    prefix: "def greet(name):\n    ",
    suffix: "return name\n"
  });

  assert.match(messages[0].content, /only the code to insert/i);
  assert.match(messages[1].content, /Language: python/);
  assert.match(messages[1].content, /def greet\(name\):/);
  assert.match(messages[1].content, /return name/);
});

test("removes markdown fences from inline code completions", () => {
  assert.equal(
    extractInlineCompletionText("```python\nreturn name\n```"),
    "return name"
  );
  assert.equal(extractInlineCompletionText("  return name  "), "  return name");
});

test("sends a chat completion request and returns its text", async () => {
  let requestUrl;
  let requestOptions;
  const result = await createChatCompletion({
    baseUrl: "https://api.example.com/v1",
    model: "test-model",
    apiKey: "test-key",
    messages: [{ role: "user", content: "hello" }],
    fetchImpl: async (url, options) => {
      requestUrl = url;
      requestOptions = options;
      return {
        ok: true,
        json: async () => ({
          choices: [{ message: { content: "  hello back  " } }]
        })
      };
    }
  });

  assert.equal(requestUrl, "https://api.example.com/v1/chat/completions");
  assert.equal(requestOptions.headers.Authorization, "Bearer test-key");
  assert.equal(JSON.parse(requestOptions.body).model, "test-model");
  assert.equal(result, "  hello back  ");
});

test("reports HTTP errors from the AI service", async () => {
  await assert.rejects(
    createChatCompletion({
      baseUrl: "https://api.example.com/v1",
      model: "test-model",
      apiKey: "test-key",
      messages: [],
      fetchImpl: async () => ({
        ok: false,
        status: 401,
        text: async () => "Unauthorized"
      })
    }),
    /HTTP 401.*Unauthorized/
  );
});

test("rejects an empty API base URL", async () => {
  await assert.rejects(
    createChatCompletion({
      baseUrl: "   ",
      model: "test-model",
      apiKey: "test-key",
      messages: [],
      fetchImpl: async () => {
        throw new Error("fetch should not be called");
      }
    }),
    /API 地址不能为空/
  );
});

test("preserves a next-line newline and Python block indentation", () => {
  assert.equal(extractInlineCompletionText("\n    return value\n"), "\n    return value");
  assert.equal(extractInlineCompletionText("```python\n    return value\n```"), "    return value");
  assert.equal(extractInlineCompletionText("  \n"), "");
});
