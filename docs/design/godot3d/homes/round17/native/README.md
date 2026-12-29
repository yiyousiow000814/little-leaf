# 两项原生几何检查为何中断

[第 52549709906 次运行](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709906) 第 1 次尝试，2026-12-29 UTC。PR #765 分支头 `a26903570eac78e4344a853eb62ee45d88adc7c9`，运行时实际检出合并预览 `ef0589ced930528a973e4bf76360ddd2ac9bef74`。对应 [#740 总入口第 3 项](https://github.com/yiyousiow000814/little-leaf/blob/0f106335ae3e0f0a1d6ce018573d2dc2add4149c/docs/design/world/codex/README.md)。

**结论为超时取消，两项都没有产生几何判定。** 两份 GitHub 检查批注均写明作业超过 7 分钟。原生可见性 oak 和坐标观察成功，手动触发的 X11 回放跳过。本页不评判浏览器任务。

|项目|检出阶段¹|进入采集步骤|取消|可用于准备工程及采集的时间|归档内最后记录|
|---|---:|---|---|---:|---|
|[角色锚点和遮挡](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709906/job/162588547049)|296.8 秒|15:18:34.440|15:20:33.323|118.9 秒|[18156712583](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709906/artifacts/18156712583) 只有 `import.log`，66%，`NectarTurn.png`|
|[同场景校准](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709906/job/162588547753)|270.9 秒|15:19:06.936|15:20:33.569|86.6 秒|[18158050162](https://github.com/yiyousiow000814/little-leaf/actions/runs/52549709906/artifacts/18158050162) 只有 `import.log`，59%，`LibraryExitTurn.png`|

¹ 从 checkout 步骤开始到下一步骤开始。两项均从 15:13:20 开始，取消后仍执行了日志上传和清理。两份导入日志均未出现 ERROR 或 WARNING。末行的资源名只说明当时正在处理哪一项，不表示资源损坏。进度为 Godot 的 reimport 阶段，不能当作整项完成百分比。

## 改动与边界

[工作流](../../../../../../.github/workflows/geometry-qa.yml)仅调长 `anatomy-evidence`、`calibration-evidence` 的作业总预算，从 7 分钟到 18 分钟，沿用同一工作流内原生可见性作业的时限。总预算涵盖检出、安装、复制工程、导入、采集以及上传。[采集代码](../../../../../../tools/geometry_qa/native.py)仍限导入 240 秒，每次采集 90 秒。角色检查仍跑正常、眨眼故障、相机故障三轮，校准仍跑同场景比较。保留原始输入、测试和失败条件。

只做精简检出仍不能保证预算充足。[工程准备代码](../../../../../../tools/build/project_layout.py)会整目录复制 game、platform/web、tests、docs/testing。在分支头统计，这些目录共 4,874 个跟踪文件、4,576,651,921 字节。按角色作业内部各次限时相加，单导入和三次采集就可占 510 秒，超过原来 420 秒的总预算。未排除任何目录。加长总时限没有缩短导入时间。

## 已验证和待验证

- 对比分支头和合并预览的 game、platform、tests、docs/testing、tools/geometry_qa、tools/build、tools/ci 和几何工作流，无差异。
- 把旧 YAML 解析为对象，仅替换两个作业的总预算，结果与本批文件逐字段相同。字节对照也仅两行变更，`git diff --check` 通过。
- CPU 资源单测 1 项通过。未在本地运行 GPU 或模拟完整 Linux 渲染。**仍须检查新提交对应的两项 GitHub 作业是否完整通过。** 若导入或采集自身到时，检查最新归档，保留内部上限和断言。

从仓库根目录复核本批改动与资源检查。旧作业日志和下载产物受 GitHub 的保留期限制。

```powershell
git -c gc.auto=0 diff a2690357 -- .github/workflows/geometry-qa.yml
python -B -m unittest discover -s tests/geometry_qa -p test_asset_sources.py -k test_live_cast_and_service_assets -v
foreach ($job in 162588547049,162588547753) {
    gh api "repos/yiyousiow000814/little-leaf/check-runs/$job/annotations" --jq '.[].message'
    gh run view 52549709906 --repo yiyousiow000814/little-leaf --job $job --log
}
```
