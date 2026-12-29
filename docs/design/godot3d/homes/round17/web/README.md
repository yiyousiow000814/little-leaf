# 网页检查的来源路径修复

## 四项失败来自同一个路径

[3dbbe63b 的运行记录](https://github.com/yiyousiow000814/little-leaf/actions/runs/52485376886) 中，九组引擎测试和 Web 导出成功。下面四项在核对导出来源时都遇到 `ENOENT`，缺失路径为仓库根目录下的 `quality/levels.json`。时间均为 2026-12-29 UTC。

| 检查 | 日志时间 | 出错位置 |
| --- | --- | --- |
| [首次营业](https://github.com/yiyousiow000814/little-leaf/actions/runs/52485376886/job/162389025324) | 09:36:15 | `fresh_tutorial_browser.js:225` 读取源文件 |
| [连接恢复](https://github.com/yiyousiow000814/little-leaf/actions/runs/52485376886/job/162389025315) | 09:37:45 | `connection_recovery_browser.js:102` 检查文件及符号链接 |
| [新版之后开旧版](https://github.com/yiyousiow000814/little-leaf/actions/runs/52485376886/job/162389025325) | 09:35:01 | `wall_compatibility_helpers.js:37` 核对预检来源 |
| [旧版已打开](https://github.com/yiyousiow000814/little-leaf/actions/runs/52485376886/job/162389025488) | 09:31:17 | 同上 |

[最终汇总](https://github.com/yiyousiow000814/little-leaf/actions/runs/52485376886/job/162396118191) 因上述检查失败而按预期阻止发布。日志未证明后续浏览器行为、断线恢复和跨版本存档流程通过，仍须完整重跑。

## 对齐导出器和浏览器

Python 导出器保留 `quality/…` 作为包内名称，实际源码在 `game/quality/`。原浏览器工具把这四项当成仓库根目录下的文件。已将 `quality.gd`、`menu.gd`、`page.gd`、`levels.json` 加入 `tests/tooling/source_paths.js` 的显式文件清单，对齐 `tools/build/project_layout.py`。历史根目录布局仍照原路径查找。没有放开整个目录，没有更改清单、摘要校验、浏览器断言或工作流。

## 可复验结果

从仓库根目录运行以下命令。

```text
node --check tests/tooling/source_paths.js
python -B tests/tooling/test_web_source_paths.py
```

- 分别用 `3dbbe63b` 和 `a2690357` 的旧解析器复核，均漏掉相同四项。
- 修复后按导出器的文件选择规则，核对 1,492 个来源名称在新旧两种目录下的解析与反向转换。核对范围是路径，未逐一导出这 1,492 个文件。
- 用原版 `verifyPreflightBinding` 在独立临时目录核对四个真实文件及简化清单。完整文件通过。逐个改动一字节或移除对应副本，八次均被拒绝。额外检查禁止越界路径，且同目录的测试文件不进入生产清单。
- 本地验证未启动浏览器或使用显卡。GitHub 必须在包含修复的同一次提交上完整运行。

## 后续运行状态

[a2690357 的运行](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709902) 已完整结束。核对[首次营业](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709902/job/162608700935)、[重连](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709902/job/162608700908)、[新后旧](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709902/job/162608700956)、[已打开旧版](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709902/job/162608701161)，四项在修复前均报同样的 quality/levels.json 路径错误。九组引擎检查和 Web 构建已通过。本次修复后的完整结果见 #765 检查页。
