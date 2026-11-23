# Python Study AI Assistant

## 0.3.0 幽灵代码

输入后暂停约 500 毫秒，自动预测下一行或一个简短代码块，以灰色虚影显示。
按 **Tab** 接受，**Esc** 忽略，**Alt+反斜杠** 手动触发；也可运行 **AI: 预测下一行（幽灵代码）**。
支持保存的代码文件和新建未保存文件。修复 Python 缩进和换行丢失，丢弃过期预测，重复请求使用缓存。

在扩展面板右上角菜单选择 **从 VSIX 安装**，选择本目录的 `python-study-ai-assistant-0.3.0.vsix`，然后重新加载 VS Code。
原来保存的 API Key 会继续使用；如果尚未设置，从状态栏 **AI 助手** 进入设置。
确保 `editor.inlineSuggest.enabled` 和 `pythonStudyAi.inlineCompletions.enabled` 均开启。
首次发送上下文时确认服务地址。补全失败可在 **输出 → Python Study AI** 查看原因。

该插件使用独立 API，不消耗 Copilot 额度，也不会增加 Copilot 或 API 余额。
需要所配置服务可用的模型和余额。当前会话未发送真实代码测试，因此尚未验证 API Key、余额和网络。

构建安装包：`python package_vsix.py`。

A small VS Code extension for inline code completion, reviewing, explaining, and continuing code with the OpenAI API.

## Features

- **AI: 检查选中代码** — identifies likely bugs, edge cases, exception-handling gaps, and readability concerns.
- **AI: 解释选中代码** — explains code in Chinese for learning.
- **AI: 辅助编写下一步代码** — suggests a next implementation step and a code example.
- Offers AI-generated inline suggestions while you type. Accept a suggestion with **Tab**.
- Uses the OpenAI API by default (`https://api.openai.com/v1`, model `gpt-4o-mini`).
- Commands are available from the Command Palette and the editor right-click menu.
- The extension activates automatically after VS Code finishes starting and adds an **AI 助手** button to the status bar.
- Results open in a separate Markdown document; the extension does not edit your source file.
- The API key is stored using VS Code SecretStorage.

Inline completion sends up to 40 lines before and after the cursor to the configured API after a 500 ms pause in typing. The extension asks once per VS Code session before sending code for inline completion. Review/explain/continue commands separately ask before sending the selected code or current file. Do not send code that contains secrets or private information.

## Setup

1. Open this folder (`vscode-ai-assistant`) in VS Code and press **F5** to launch an Extension Development Host.
2. In the new VS Code window, the extension activates automatically after startup. Click **AI 助手** in the status bar and choose **设置 OpenAI API Key**.
3. Create an API key in the OpenAI developer platform and enter it in VS Code. The key is saved in VS Code SecretStorage; do not paste it into chat or source files.
4. Start typing code. The first inline completion asks permission to send nearby code to the OpenAI API. Press **Tab** to accept a suggestion. The status bar menu can turn inline completion off.
5. Configure `pythonStudyAi.model` in Settings if you want to use another model available to your API account. Configure `pythonStudyAi.baseUrl` only if you use a compatible API endpoint other than OpenAI.

F5 runs the extension in a separate development window; it does not install it into your regular VS Code profile. To use it on every normal VS Code launch, package and install the extension into that profile.

This extension requires an OpenAI API key, API access, and network access. ChatGPT or Copilot subscriptions do not include OpenAI API usage; API calls are billed separately by OpenAI.

## Tests

Run `npm test` from this folder to test the API client.
