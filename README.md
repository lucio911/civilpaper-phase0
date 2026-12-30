# CivilPaper · 土木论文早报
手机优先的土木工程期刊阅读台。**先试用：** 打开 [docs/index.html](docs/index.html)，点 GitHub 的“Download raw file”按钮保存为 `index.html`，用手机或电脑浏览器打开即可搜索、筛选和收藏。

**Pages 发布状态：** 已构建并部署，但默认项目网址重定向到了帐户继承的 HTTP 自定义域名，未通过独立 HTTPS 公网校验。仓库快照仍可下载。未改动帐户主页或 DNS；没有启用真实推送。

可搜索论文、按期刊与方向筛选、查看 DOI 和数据来源，收藏只保存在当前浏览器。测试覆盖 TUST、Computers and Geotechnics、JGGE 和 Géotechnique。跨来源按 DOI 去重；“本轮新发现”指新收录，不代表当天发表。题录无法支撑的结论不作推断。

## 测试范围
本仓库公开的是书目信息，不存储期刊全文或原始摘要。首次发布包含 174 条去重题录。网页为 GitHub Pages 静态页面；AI 服务、真实手机通知和定时任务均未启用，不要求 NAS。

## 手动核验
- 本地生成静态快照：`python civilpaper.py --mode offline`。使用 Python 3.11+，仅标准库。
- 重新采集公开题录：`python civilpaper.py --mode live`。产物写入 `dist/`；仅更新数据来源能提供的字段。
- 单元测试：`python -m unittest discover -s tests -v`。
- Actions 的手动预览不使用密钥、不推送消息。收藏和私有订阅不应提交至本公开仓库。
