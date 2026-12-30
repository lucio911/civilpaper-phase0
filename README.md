# CivilPaper · 土木论文早报

**[打开正式独立网页 →](https://lucio911.github.io/civilpaper-phase0/)**　 ·　[更新记录](https://github.com/lucio911/civilpaper-phase0/actions)　 ·　[数据状态](https://lucio911.github.io/civilpaper-phase0/status.json)

手机优先的土木工程期刊阅读台，可搜索论文，按期刊与研究方向筛选、查看 DOI 和数据来源。收藏只保存在当前浏览器。无需 NAS 或常开电脑。

## 更新与筛选

覆盖四种测试期刊：Tunnelling and Underground Space Technology、Computers and Geotechnics、JGGE、Géotechnique。按 DOI 去重；仅当出版商 PII 能唯一对应时归并 RSS 来源。其余无 DOI 条目单列待核，不纳入论文数和推荐。当天新收录不等于当天发表。摘要和日期无法核实时不作推断。

- 每日北京时间 07:50 开始自动采集题录、单元测试、发布和 HTTPS 内容哈希验证。GitHub 调度可能延迟或错过；以网页更新时间/来源健康和 Actions 运行结果为准。
- 2026-12-30 10:41（北京时间）线上验收：180 个不同 DOI、5 条精选、167 条待核 RSS 线索、7 个来源正常、29 项单元测试通过。
- 期刊全文和原始摘要不存入公开仓库。真实 AI 总结及手机通知目前均未开通；定时流程只更新公开题录。

## 手动核验与备用

- [docs/index.html](docs/index.html) 是早期离线快照；下载后可浏览，但不代表最新线上内容。
- 本地生成当前仓库快照：`python civilpaper.py --mode offline`。需要 Python 3.11+，仅标准库。
- 采集公开题录：`python civilpaper.py --mode live`，产物写入 `dist/`。
- 单元测试：`python -m unittest discover -s tests -v`。
- Actions 手动预览默认不发布、不使用密钥、不发送通知。不要提交个人收藏、私密订阅或密钥至此公开仓库。
- 暂停每日更新：将本仓库的 `CIVILPAPER_SCHEDULE_ENABLED` 变量设为 `false`，或禁用该工作流。
