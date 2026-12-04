# Uber Evals

[English](README.md) · **简体中文**

用「不启用 Skill」和「启用 Skill」（或新旧版本）的配对消融实验，判断 Agent Skill 是否改善结果、工具执行轨迹或成本。根据 [Uber Engineering 的公开文章](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/) 改编，**非 Uber 官方项目**。内附零外部依赖的 Python 辅助脚本（`uber-evals/scripts/uber_eval.py`）用于盲评打包与结果汇总；实跑能力仍取决于客户端和你已有的执行环境。

## 安装

先下载本仓库（GitHub → Code → Download ZIP），或执行：

```bash
git clone https://github.com/iamgusdev/uber-evals.git uber-evals-src
```

**复制内层 `uber-evals/` 技能目录**，其中含 `SKILL.md`、`references/` 和可选的 Codex 界面配置。不要把外层仓库、`README.md` 或 `eval/` 放进客户端的 Skills 路径。下表中的项目路径相对于你要工作的项目根目录，而不是下载目录。以 Codex 为例：

```bash
# 从你的项目根目录执行，将路径改为刚下载的仓库
mkdir -p .agents/skills
cp -R /path/to/uber-evals-src/uber-evals .agents/skills/
# 结果：.agents/skills/uber-evals/SKILL.md
```

其他客户端也复制同一个目录，换下面的目标路径即可。不建议在同一客户端可发现的多个位置安装同名副本。

| 客户端 | 安装位置（该目录内直接放 SKILL.md） | 调用与检查 |
| --- | --- | --- |
| [Codex CLI / IDE](https://learn.chatgpt.com/docs/build-skills) | 项目：`.agents/skills/uber-evals/`；个人：`~/.agents/skills/uber-evals/` | 输入 `$uber-evals` 后追加请求；用 `/skills` 或 `$` 选择器确认能搜到。 |
| [Claude Code](https://code.claude.com/docs/en/skills) | 项目：`.claude/skills/uber-evals/`；个人：`~/.claude/skills/uber-evals/` | 输入 `/uber-evals` 后追加请求；输入 `/` 检查命令列表。 |
| [Cursor](https://cursor.com/help/customization/skills) | 项目：`.cursor/skills/uber-evals/`；个人：`~/.cursor/skills/uber-evals/` | Agent 聊天中输入 `/uber-evals`，或输入 `@` 选择对应 Skill。个人 Skill 不自动用于云端；需要时按官方文档启用同步。 |
| [OpenCode](https://opencode.ai/docs/skills) | 项目：`.opencode/skills/uber-evals/`；个人：`~/.config/opencode/skills/uber-evals/` | 输入「先用 `skill` 工具加载 `uber-evals`，再评测……」。查看工具记录里的实际加载；不要把它当作内置斜杠命令。 |
| [VS Code + GitHub Copilot](https://code.visualstudio.com/docs/agent-customization/agent-skills) | 项目：`.github/skills/uber-evals/`；个人：`~/.copilot/skills/uber-evals/` | 打开 Copilot Agent 聊天，输入 `/` 选择 `uber-evals`，或在请求中点名；在 Agent Customizations → Skills 检查是否被当前会话发现。 |
| [Google Antigravity](https://antigravity.google/docs/skills) | 工作区：`.agents/skills/uber-evals/` | 输入 `/uber-evals` 后追加请求；先在 `/` 菜单确认是否可见。 |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/)（仍在使用的环境） | 项目：`.gemini/skills/uber-evals/`；个人：`~/.gemini/skills/uber-evals/` | 运行 `/skills reload` 和 `/skills list`，再输入「使用 uber-evals 评测……」。出现激活提示时确认。 |
| [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)（有 Skills 上传入口的账户） | 在下载仓库的根目录运行 `zip -r uber-evals-skill.zip uber-evals`。在 Skills → Add → Upload from your computer 上传这个只包含 Skill 的压缩包。 | 等扫描通过后，在新对话中用 `@` 选择 Uber Evals，再输入任务。界面和工作区权限以当前账户为准。 |
| [Claude.ai](https://support.claude.com/en/articles/12512180-use-skills-in-claude)（支持自定义 Skill 的账户） | 使用上面同样的 Skill-only ZIP；在 Customize → Skills 上传并启用。需要时先启用代码执行与文件创建。 | 在新对话明确说「使用 Uber Evals……」，并在 Skills 列表检查是否启用；不要照搬 Claude Code 的斜杠调用。 |

客户端文档路径已核对；未在上表每个客户端逐一实装。看不到 Skill 时，检查是否多包了一层目录、是否打开了正确工作区、当前客户端是否有权读取目录，然后重开会话。远程客户端要把 Skill 安装到它实际运行的工作区；本机目录不一定会同步。

## 怎么用

先安装的是**评测器 Uber Evals**，不是**被测 Skill**。提供被测 `SKILL.md` 的路径或内容、它应该处理的任务、几个样例和不允许的操作。然后选一种模式：

**1. 只设计，不运行**

> 使用 uber-evals，为 `./skills/form-check/SKILL.md` 设计对照评测。它负责把中文 UI 验收条件变成浏览器测试。先给我 3 个用例、期望结果、结果与过程的评分标准，以及一个不应触发的请求。只设计，不运行，也不修改仓库。

**2. 实跑小规模对照**

> 使用 uber-evals 实跑。A 不加载 form-check，B 加载；用同一模型、同一项目快照和两个合成任务，每组每题跑两次，使用独立干净会话。禁止写入外部系统。固定评分后匿名评审，给出逐题证据、胜平负和无法判断的项目。

A 组环境不要安装、加载或被告知被测 Skill 的内容。若你的客户端不能在同等条件下启动隔离会话，可以手工建两套工作区、分别收集输出和日志，再让 Uber Evals 打分。不能隔离或没有实跑记录时，报告应标记局限，不能把模拟写成实测。

**3. 分析已有记录**

> 使用 uber-evals 分析这些 A/B 输出和工具日志。区分结果失败、未运行和证据未知。缺可比计时或 token 记录就不要判断成本；把已证实的失败整理为回归用例。

第一次建议先做一题：例如按钮默认显示操作结果；配置为 `false` 时不显示，但业务操作仍然完成。只检查“不弹提示”会漏掉“操作根本没完成”的错误。

## 示例评测与参考

- [英文版 Skill 复测（英文报告）](eval/english-retest/REPORT.md)：两道中文题、一道英文题，启用英文 Skill 得 20/21，不启用得 13/21。仅为盲评冒烟测试。
- [中文版 Skill 的首次实测](eval/REPORT.md)：同一批两题，四个独立试次，匿名评分。从 8/14 到 13/14 的提升来自过程规范，不是结果正确性。仅为冒烟观察。
- [评测操作与报告模板](uber-evals/references/protocol.md)
- [Agent Skills 格式规范](https://agentskills.io/specification) · [Uber Engineering 原文](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/)
