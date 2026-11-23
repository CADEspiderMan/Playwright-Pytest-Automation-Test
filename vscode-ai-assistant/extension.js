const vscode = require("vscode");
const {
  buildInlineCompletionMessages,
  createChatCompletion,
  extractInlineCompletionText
} = require("./aiClient");

const API_KEY_SECRET = "pythonStudyAi.apiKey";
const MAX_CONTEXT_LINES = 40;
const COMPLETION_DEBOUNCE_MS = 500;
const COMPLETION_TIMEOUT_MS = 15_000;
let sharingConsent;
let sharingConsentBaseUrl;

function getCodeContext() {
  const editor = vscode.window.activeTextEditor;
  if (!editor) {
    void vscode.window.showInformationMessage("请先打开一个代码文件。");
    return undefined;
  }

  const selectedText = editor.document.getText(editor.selection);
  const isSelection = !editor.selection.isEmpty && selectedText.trim().length > 0;
  const code = isSelection ? selectedText : editor.document.getText();
  if (!code.trim()) {
    void vscode.window.showInformationMessage("当前没有可供 AI 处理的代码。");
    return undefined;
  }

  return {
    code,
    language: editor.document.languageId,
    isSelection
  };
}

async function confirmCodeSharing(baseUrl, isSelection) {
  const source = isSelection ? "当前选中的代码" : "当前整个文件";
  const choice = await vscode.window.showWarningMessage(
    `${source}将发送到以下 AI 服务进行处理：${baseUrl}`,
    { modal: true },
    "发送代码并继续"
  );
  return choice === "发送代码并继续";
}

async function requestAiResult(codeContext, instruction, extension) {
  const configuration = vscode.workspace.getConfiguration("pythonStudyAi");
  const baseUrl = configuration.get("baseUrl", "https://api.openai.com/v1");
  const model = configuration.get("model", "gpt-4o-mini");
  const approved = await confirmCodeSharing(baseUrl, codeContext.isSelection);
  if (!approved) {
    return undefined;
  }

  const apiKey = await extension.secrets.get(API_KEY_SECRET);
  if (!apiKey) {
    const action = await vscode.window.showErrorMessage(
      "尚未设置 AI API Key。",
      "设置 API Key"
    );
    if (action === "设置 API Key") {
      await vscode.commands.executeCommand("pythonStudyAi.setApiKey");
    }
    return undefined;
  }

  const codeFence = codeContext.language.replace(/[^a-zA-Z0-9_+-]/g, "") || "text";
  const result = await createChatCompletion({
    baseUrl,
    model,
    apiKey,
    messages: [
      {
        role: "system",
        content: "你是耐心的中文编程学习助手。请给出准确、可执行、适合学习者理解的回答。"
      },
      {
        role: "user",
        content: `${instruction}\n\n代码语言：${codeContext.language}\n代码：\n\`\`\`${codeFence}\n${codeContext.code}\n\`\`\``
      }
    ]
  });

  return result;
}

async function showResult(title, result) {
  if (!result) {
    return;
  }

  const document = await vscode.workspace.openTextDocument({
    language: "markdown",
    content: `# ${title}\n\n${result}\n`
  });
  await vscode.window.showTextDocument(document, { preview: false });
}

function registerAiCommand(context, command, title, instruction) {
  context.subscriptions.push(
    vscode.commands.registerCommand(command, async () => {
      const codeContext = getCodeContext();
      if (!codeContext) {
        return;
      }

      try {
        const result = await requestAiResult(codeContext, instruction, context);
        await showResult(title, result);
      } catch (error) {
        void vscode.window.showErrorMessage(
          `AI 处理失败：${error instanceof Error ? error.message : String(error)}`
        );
      }
    })
  );
}

function requestCodeSharingConsent(baseUrl) {
  if (!sharingConsent || sharingConsentBaseUrl !== baseUrl) {
    sharingConsentBaseUrl = baseUrl;
    sharingConsent = vscode.window.showWarningMessage(
      `行内补全会在你编写代码时，将光标附近的代码发送到 OpenAI API（${baseUrl}）。API 会产生用量费用。是否允许本次 VS Code 会话发送？`,
      { modal: true },
      "允许本次会话"
    ).then((choice) => choice === "允许本次会话");
  }
  return sharingConsent;
}

function waitForCompletionDebounce(token) {
  if (token.isCancellationRequested) {
    return Promise.resolve(false);
  }

  return new Promise((resolve) => {
    const timer = setTimeout(() => {
      cancellation.dispose();
      resolve(!token.isCancellationRequested);
    }, COMPLETION_DEBOUNCE_MS);
    const cancellation = token.onCancellationRequested(() => {
      clearTimeout(timer);
      cancellation.dispose();
      resolve(false);
    });
  });
}

function registerInlineCompletionProvider(context, outputChannel, statusItem) {
  let cached;
  const provider = {
    async provideInlineCompletionItems(document, position, _context, token) {
      const version = document.version;
      if (!vscode.workspace.isTrusted) return [];
      const configuration = vscode.workspace.getConfiguration("pythonStudyAi");
      if (!configuration.get("inlineCompletions.enabled", true)) {
        return [];
      }

      const apiKey = await context.secrets.get(API_KEY_SECRET);
      if (!apiKey) {
        return [];
      }

      const startLine = Math.max(0, position.line - MAX_CONTEXT_LINES);
      const endLine = Math.min(document.lineCount - 1, position.line + MAX_CONTEXT_LINES);
      const prefix = document.getText(
        new vscode.Range(startLine, 0, position.line, position.character)
      );
      const suffix = document.getText(
        new vscode.Range(position.line, position.character, endLine, document.lineAt(endLine).text.length)
      );
      if (!prefix.trim() && !suffix.trim()) {
        return [];
      }

      const baseUrl = configuration.get("baseUrl", "https://api.openai.com/v1");
      if (!(await requestCodeSharingConsent(baseUrl)) || token.isCancellationRequested) {
        return [];
      }
      if (_context.triggerKind !== vscode.InlineCompletionTriggerKind.Invoke && !(await waitForCompletionDebounce(token))) {
        return [];
      }
      if (document.version !== version || document.isClosed) return [];
      const cacheKey = JSON.stringify([document.uri.toString(), version, position.line, position.character, baseUrl, configuration.get("model")]);
      if (cached?.key === cacheKey) return cached.items;

      const controller = new AbortController();
      const cancellation = token.onCancellationRequested(() => controller.abort());
      try {
        const content = await createChatCompletion({
          baseUrl,
          model: configuration.get("model", "gpt-4o-mini"),
          apiKey,
          messages: buildInlineCompletionMessages({
            language: document.languageId,
            prefix,
            suffix
          }),
          timeoutMs: COMPLETION_TIMEOUT_MS,
          signal: controller.signal
        });

        if (token.isCancellationRequested || document.version !== version || document.isClosed) {
          return [];
        }

        const completion = extractInlineCompletionText(content);
        if (!completion) {
          return [];
        }

        const items = [
          new vscode.InlineCompletionItem(
            completion,
            new vscode.Range(position, position)
          )
        ];
        cached = { key: cacheKey, items };
        statusItem.tooltip = "幽灵代码已就绪：Tab 接受，Esc 忽略，Alt+\\ 手动预测。";
        return items;
      } catch (error) {
        if (token.isCancellationRequested || error?.name === "AbortError") {
          return [];
        }

        const message = error instanceof Error ? error.message : String(error);
        outputChannel.appendLine(`行内补全失败：${message}`);
        statusItem.tooltip = `AI 助手行内补全失败：${message}。点击打开助手菜单。`;
        return [];
      } finally {
        cancellation.dispose();
      }
    }
  };

  context.subscriptions.push(
    vscode.languages.registerInlineCompletionItemProvider([{ scheme: "file" }, { scheme: "untitled" }], provider)
  );
}

function activate(context) {
  const outputChannel = vscode.window.createOutputChannel("Python Study AI");
  context.subscriptions.push(outputChannel);

  const assistantStatus = vscode.window.createStatusBarItem(
    vscode.StatusBarAlignment.Right,
    100
  );
  assistantStatus.text = "$(sparkle) AI 助手";
  assistantStatus.tooltip = "打开 Python 学习 AI 助手";
  assistantStatus.command = "pythonStudyAi.openAssistant";
  assistantStatus.show();
  context.subscriptions.push(assistantStatus);
  registerInlineCompletionProvider(context, outputChannel, assistantStatus);

  const configuration = vscode.workspace.getConfiguration("pythonStudyAi");
  const apiKeyConfigured = context.secrets.get(API_KEY_SECRET).then((apiKey) => {
    assistantStatus.tooltip = apiKey
      ? "OpenAI 行内代码补全已就绪；首次发送代码前会请求确认。点击打开学习助手。"
      : "尚未设置 OpenAI API Key。点击打开学习助手并设置 API Key。";
  }, (error) => {
    const message = error instanceof Error ? error.message : String(error);
    outputChannel.appendLine(`读取 OpenAI API Key 状态失败：${message}`);
    assistantStatus.tooltip = `读取 API Key 状态失败：${message}。点击打开助手菜单。`;
  });

  context.subscriptions.push(
    vscode.commands.registerCommand("pythonStudyAi.predictNextLine", async () => {
      if (!vscode.window.activeTextEditor) return;
      if (!await context.secrets.get(API_KEY_SECRET)) {
        await vscode.commands.executeCommand("pythonStudyAi.setApiKey");
      }
      const inlineSettings = vscode.workspace.getConfiguration("editor", vscode.window.activeTextEditor.document.uri);
      if (!inlineSettings.get("inlineSuggest.enabled", true)) {
        void vscode.window.showInformationMessage("请在设置中开启 Editor: Inline Suggest Enabled，以显示幽灵代码。");
        return;
      }
      await vscode.commands.executeCommand("editor.action.inlineSuggest.trigger");
    }),
    vscode.commands.registerCommand("pythonStudyAi.openAssistant", async () => {
      const selectedAction = await vscode.window.showQuickPick(
        [
          { label: "$(sparkle) 预测下一行（幽灵代码）", command: "pythonStudyAi.predictNextLine" },
          { label: "$(bug) 检查当前代码", command: "pythonStudyAi.reviewCode" },
          { label: "$(book) 解释当前代码", command: "pythonStudyAi.explainCode" },
          { label: "$(edit) 辅助编写下一步代码", command: "pythonStudyAi.continueCode" },
          { label: "$(key) 设置 OpenAI API Key", command: "pythonStudyAi.setApiKey" },
          {
            label: configuration.get("inlineCompletions.enabled", true)
              ? "$(circle-slash) 关闭行内代码补全"
              : "$(check) 开启行内代码补全",
            command: "pythonStudyAi.toggleInlineCompletions"
          }
        ],
        { placeHolder: "选择 AI 学习辅助功能" }
      );
      if (selectedAction) {
        await vscode.commands.executeCommand(selectedAction.command);
      }
    })
  );

  registerAiCommand(
    context,
    "pythonStudyAi.reviewCode",
    "代码检查结果",
    "请检查这段代码的潜在错误、边界条件、异常处理、可读性和安全问题。按“问题、原因、建议修改”组织回答；没有明显问题时也请说明。"
  );
  registerAiCommand(
    context,
    "pythonStudyAi.explainCode",
    "代码解释",
    "请按执行顺序解释这段代码，包括关键语法、变量/函数作用和初学者容易忽略的地方。"
  );
  registerAiCommand(
    context,
    "pythonStudyAi.continueCode",
    "下一步代码建议",
    "根据现有代码，先简要说明合理的下一步实现目标，再给出可以衔接的代码示例和必要说明。不要假定未提供的项目接口。"
  );

  context.subscriptions.push(
    vscode.commands.registerCommand("pythonStudyAi.toggleInlineCompletions", async () => {
      const currentConfiguration = vscode.workspace.getConfiguration("pythonStudyAi");
      const enabled = currentConfiguration.get("inlineCompletions.enabled", true);
      await currentConfiguration.update(
        "inlineCompletions.enabled",
        !enabled,
        vscode.ConfigurationTarget.Global
      );
      void vscode.window.showInformationMessage(
        `AI 行内代码补全已${enabled ? "关闭" : "开启"}。`
      );
    }),
    vscode.commands.registerCommand("pythonStudyAi.setApiKey", async () => {
      const apiKey = await vscode.window.showInputBox({
        title: "设置 AI API Key",
        prompt: "API Key 将安全保存在 VS Code SecretStorage 中。",
        password: true,
        ignoreFocusOut: true
      });
      if (apiKey === undefined) {
        return;
      }
      if (!apiKey.trim()) {
        void vscode.window.showErrorMessage("API Key 不能为空。");
        return;
      }

      await context.secrets.store(API_KEY_SECRET, apiKey.trim());
      assistantStatus.tooltip = "OpenAI 行内代码补全已就绪；首次发送代码前会请求确认。点击打开学习助手。";
      void vscode.window.showInformationMessage("OpenAI API Key 已安全保存。");
    }),
    vscode.commands.registerCommand("pythonStudyAi.removeApiKey", async () => {
      await context.secrets.delete(API_KEY_SECRET);
      assistantStatus.tooltip = "尚未设置 OpenAI API Key。点击打开学习助手并设置 API Key。";
      void vscode.window.showInformationMessage("已删除保存的 AI API Key。");
    })
  );
}

module.exports = { activate };
