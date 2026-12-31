# CivilPaper · 土木论文早报

**[打开正式独立网页 →](https://lucio911.github.io/civilpaper-phase0/)**　 ·　[更新记录](https://github.com/lucio911/civilpaper-phase0/actions)　 ·　[数据状态](https://lucio911.github.io/civilpaper-phase0/status.json)

手机优先的土木工程期刊阅读台，可搜索论文，按期刊与研究方向筛选、查看 DOI 和数据来源。收藏只保存在当前浏览器。无需 NAS 或常开电脑。

## 更新与筛选

覆盖四种测试期刊：Tunnelling and Underground Space Technology、Computers and Geotechnics、JGGE、Géotechnique。按 DOI 去重；仅当出版商 PII 能唯一对应时归并 RSS 来源。其余无 DOI 条目单列待核，不纳入论文数和推荐。当天新收录不等于当天发表。摘要和日期无法核实时不作推断。

- 每日北京时间 07:50 开始自动采集题录、单元测试、发布和 HTTPS 内容哈希验证。GitHub 调度可能延迟或错过；以网页更新时间/来源健康和 Actions 运行结果为准。
- 2026-12-30 10:41（北京时间）线上验收：180 个不同 DOI、5 条精选、167 条待核 RSS 线索、7 个来源正常、29 项单元测试通过。
- 期刊全文和原始摘要不存入公开仓库。独立 AI 摘要与 ntfy 手机通知由同一个 GitHub Actions 定时流程分别驱动，缺少凭证自动跳过，不影响每日题录。网页显示本次配置状态和实际摘要数量，不把脚本通过视为手机收到。

## 手动核验与备用

- [docs/index.html](docs/index.html) 是早期离线快照；下载后可浏览，但不代表最新线上内容。
- 本地生成当前仓库快照：`python civilpaper.py --mode offline`。需要 Python 3.11+，仅标准库。
- 采集公开题录：`python civilpaper.py --mode live`，产物写入 `dist/`。
- 单元测试：`python -m unittest discover -s tests -v`。
- Actions 手动预览默认不发布、不使用密钥、不发送通知。不要提交个人收藏、私密订阅或密钥至此公开仓库。
- 暂停每日更新：将本仓库的 `CIVILPAPER_SCHEDULE_ENABLED` 变量设为 `false`，或禁用该工作流。

## 启用独立摘要与 Android 推送

仅仓库所有者配置。不要将 API Key、私有主题或令牌写入聊天、代码、Issue、Actions 手动运行表单或网站。无需 NAS，也不使用本机或 ChatGPT/Codex 额度。

**独立 AI：** 需要已授权、不产生收费且硬性阻止超额计费的 HTTPS 模型服务，明确支持 OpenAI 兼容的 `/chat/completions`，接受 `gpt-6.2-astra` 与 `reasoning_effort=ultra`，响应能核对同一模型标识。ChatGPT Plus 订阅本身不是 API 凭证，也不能用 ChatGPT 登录令牌代替。没有符合条件的服务就保持题录模式，不会调用替代模型。推理请求/响应的标识不能证明服务商内部路由。
1. 在[仓库 Secrets](https://github.com/lucio911/civilpaper-phase0/settings/secrets/actions)新增 `AI_API_KEY`；[仓库 Variables](https://github.com/lucio911/civilpaper-phase0/settings/variables/actions)新增 `AI_BASE_URL`（服务商提供的无密钥基础 URL，包括需要的 /v1，不含末尾 /chat/completions）。确认服务端有零费用保障后，才将 `AI_FREE_CONFIRMED` 设为 `true`。
2. 默认每轮最多5次、每月100次。计数限制不是价格保障。只有匹配方向且有可用公开摘要的工作才请求模型；对不获证据支持的字段不展示，按论文/摘要缓存，状态不明不重复提交。成功生成的中文摘要公开展示；只提交未保密的文献信息。

**Android 手机：** 先在 ntfy 客户端配置自己在 ntfy.sh 已有权限的私有主题，并开启系统通知；手机需有读权限。向同一主题配置有发布权限的最小权限凭证，确保未授权者不能读写。随机主题名不是访问控制；若账户没有私有主题，请不要改用公开主题或直接开通付费服务。
1. 在同一[仓库 Secrets](https://github.com/lucio911/civilpaper-phase0/settings/secrets/actions)分别新增 `NTFY_TOPIC`（主题名，不含网址）及 `NTFY_TOKEN`（发布令牌）。只支持 https://ntfy.sh，不传递私人笔记。
2. 配妥当日起，线上发布经校验后每天至多推送一次（包括精选题名和已有摘要，无摘要标“仅题录”）。07:50 日更可能延迟：08:30 前发起的通知会尽量延时至08:30，之后完成则当时推送。Actions 的 accepted 是服务端确认，不是手机送达回执。
3. 即时验收可在 [Actions](https://github.com/lucio911/civilpaper-phase0/actions/workflows/civilpaper.yml) 的 Run workflow 选 main，打开 publish、live_sources 和要测试的 enable_ai 或 notify。只设置了其中一项的凭证即可独立验收。不要为了测试一天内重复发送；服务端是否接收不明时不重发。
4. 暂停单项功能可将对应 Repository variable `AI_ENABLE` 或 `NTFY_ENABLE` 设为 `false`；不影响题录与另一项功能。

### 免费方式：Android Chrome Web Push（推荐）

无需另一个通知账户、付费服务或自己的服务器。在手机 Chrome 打开[绑定页面](https://lucio911.github.io/civilpaper-phase0/push-setup.html)，点击绑定并允许通知；点击复制配置，再直接粘贴到[GitHub Actions Secret](https://github.com/lucio911/civilpaper-phase0/settings/secrets/actions/new)（Name: `WEB_PUSH_CONFIG`）。配置含 VAPID 私钥和订阅秘密，浏览器在本地生成；不自动上传、不写持久浏览器存储、不公开展示。每个仓库绑定一台手机。若已有配置，重新绑定后编辑同名 Secret。不要在聊天发密钥。网页底部链接提供本机通知测试、GitHub 远程推送测试及取消绑定。

每日实际发布校验通过后尝试发送一条公开论文简报；时间取决于 GitHub 调度，Chrome Web Push 不支持 ntfy 的定时延迟选项，因此可能早于或晚于 08:30。接收端须允许 Chrome 通知并能连接 FCM。若同时配置 ntfy，优先 Chrome Web Push，且投递状态不明时不会自动回退/重发。手机换机、订阅失效或撤销通知权限后需重新配置。系统推送服务接收不等于手机已显示，要看 Android 通知栏。

不需推送时，将仓库变量 `WEB_PUSH_ENABLE` 设为 `false` 或删除 Secret 并取消手机订阅。服务只接受 Chrome FCM HTTPS 订阅，使用锁定依赖加密 VAPID，配置永不进入网页数据、仓库文件或日志。浏览器通知设置参阅 [Push API](https://developer.mozilla.org/en-US/docs/Web/API/PushManager/subscribe)。
