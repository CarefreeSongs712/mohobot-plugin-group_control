# mohobot-plugin-group_control

Mohobot 群组控管插件：按群号配置 LLM 排除群与完全禁用 Bot 的群。

## 功能

- **LLM 排除群**（`llm_excluded_groups`）：群内不回复 LLM 聊天消息（`@`、引用、`ping` 均静默）；插件命令与内置命令仍正常执行。
- **完全禁用 Bot 的群**（`disabled_groups`）：群消息仍先归档到 history，随后不处理该群任何消息、通知、申请等群事件，不执行插件、命令、LLM；传输层同时禁止向该群发送消息（含插件、工具与后台任务）。查询与私聊不受影响。

两项名单每次判定时读取最新 `plugin_config`，在 Web 面板保存后立即热生效，无需重启或重载插件。插件被整体禁用时两项策略都不生效；重新启用后按已保存配置恢复。

## 安装与启用

1. 在 Mohobot Web 面板打开「插件市场」，刷新索引后找到「群组控管」（`group_control`）并安装；或由维护者把本仓库内容放入 `data/plugins/group_control/`。
2. 插件默认启用；在「插件管理」列表中确认 `group_control` 已加载。宿主版本需 `>=0.2.1`（`metadata.yaml` 的 `mohobot_version` 约束）。
3. 点击该插件的「配置」，填写群号列表并保存。

宿主需要从 **0.2.0** 起支持同步群控策略钩子 `group_llm_excluded(group_id)` 与 `group_disabled(group_id)`（`api_version: 1` 的配套群控扩展）。插件清单要求 `mohobot_version: ">=0.2.1"`：0.1.x 缺少钩子，0.2.0 内置了同名临时副本，两者都会被兼容性校验拒绝，避免群控静默失效或覆盖宿主内置插件；宿主自 0.2.1 起不再内置 `group_control`，只从插件市场安装本外置插件。

## 配置

位置：「插件管理 → group_control → 配置」。配置文件由宿主保存到 `data/plugins_config/group_control.json`。

| 配置项 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `llm_excluded_groups` | 列表（面板中以逗号分隔输入） | `[]` | LLM 排除群号；群内不回复 LLM 聊天与 `ping`，命令/插件不受影响 |
| `disabled_groups` | 列表（面板中以逗号分隔输入） | `[]` | 完全禁用 Bot 的群号；入站归档后阻断全部群事件下游，并拦截向该群发送消息 |

- 群号为正整数；空白项、非数字、零、负数与重复项会被忽略。
- 配置以字符串列表保存（面板输入按逗号拆分），插件解析时转换为正整数集合。
- 保存后立即生效；清空列表并保存即恢复对应群的正常行为。

## 命令与权限

本插件不注册任何命令、LLM 工具或定时任务。修改配置需要访问已认证的 Mohobot Web 面板；插件自身不检查管理员 QQ，权限沿用面板配置权限。

## 数据、网络与依赖

- **数据**：不写私有数据、不创建文件；唯一持久化是宿主管理的 `data/plugins_config/group_control.json`。
- **网络**：不发起任何网络请求，不建立连接，不读取环境变量或凭据。
- **依赖**：仅使用 Python 3.12 标准库；无第三方依赖，无 `requirements.txt`。运行在 Mohobot 宿主进程内，以宿主权限执行。
- **导入边界**：只使用插件入口与标准库，不导入 `mohobot` 内部模块；依赖宿主调用群控策略钩子。

## 行为边界与已知限制

- 完全禁用群内收到的消息仍会写入 history 原始归档；禁用只阻止 Bot 处理与发送，不删除归档。
- LLM 排除群与完全禁用群同时配置时，以完全禁用为准。
- 完全禁用同时拦截入站群事件（消息/通知/申请等）与出站群消息动作（`send_group_msg`、`send_group_forward_msg`、`send_msg` 群目标、异步后缀等）；查询类接口与私聊不拦截。
- 宿主核心自 0.2.0 起移除旧版 `GlobalConfig.llm_excluded_groups`；从旧核心迁移时需在本插件配置中重新填写原 LLM 排除群号。宿主 0.2.0 的临时内置副本已在 0.2.1 移除，本插件从插件市场独立分发。
- 多插件同时实现策略钩子时，任意启用插件返回 `True` 即生效；插件加载时校验策略钩子必须为同步函数。

## 本地开发

```bash
python -m compileall -q .
python -m pytest -q tests
ruff check --select E9,F63,F7 .
```

`tests/test_plugin.py` 可完全离线运行，不依赖真实 OneBot、模型或生产数据。

## 许可

MIT，见 `LICENSE`。
