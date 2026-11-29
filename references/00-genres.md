# 00 · 片种：先定拍哪一类片

同一个 brief 可以拍成很多种片。片种决定了成本、周期、能讲什么、讲不了什么，所以在想创意之前先圈定 1–2 个片种，创意 slate 里的每个方向也要标出片种。

## 两条轴

- **剧情**：有（角色 + 冲突 + 转折）/ 弱（有人，但不是戏）/ 无（演示、情绪、信息）。
- **画面来源**：实拍、3D / CG、2D 插画、产品界面、文字、AI 生成，或混合。

行业里说的"真人剧情""3D 剧情""纯产品演绎"，就是这两条轴上的不同位置。

## 九个片种速查

| # | 片种 | 剧情 | 画面 | 一句话 | 公开案例 | 制作路径 | 典型周期 | 细则 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 真人实拍剧情 | 有 | 实拍 | 人物用产品过关的小故事 | Apple The Underdogs、Slack × Sandwich | F，或改走 A | 4–12 周 | `genres/01-live-action-narrative.md` |
| 2 | 3D / CG 角色剧情 | 有 | CG、定格、风格化 3D | 角色的情感故事，产品可以只出现一下 | Chipotle The Scarecrow、Apple Share Your Gifts | A 或 G | 数月（AI 数周） | `genres/02-cg-character.md` |
| 3 | 2D 解说动画 | 弱 | 2D 插画 | 把一个陌生概念讲明白 | Dropbox × Common Craft | B | 2–6 周 | `genres/03-explainer.md` |
| 4 | 产品演绎 / 发布片 | 无 | 界面、产品渲染 | 产品本身当主角，只给一个承诺 | Linear、Raycast、Figma Motion、Dyson | B、C、G | 1–4 周 | `genres/04-product-film.md` |
| 5 | 屏幕叙事 Screenlife | 有 | 界面 | 故事全在一块屏幕上发生 | Google Parisian Love、Dropbox For All Things Worth Saving | B + `screenlife_template.html` | 1–3 周 | `genres/05-screenlife.md` |
| 6 | 动态文字 / 卡点 / 宣言 | 无 | 文字 + 音乐 | 字和节拍承担全部信息 | Verizon 5G、Spotify Wrapped | E | 1–3 周 | `genres/06-kinetic-type.md` |
| 7 | 人物 + 界面浮层 | 有 | 实拍或 AI + 界面 | 人负责情绪，浮层负责证据 | Microsoft Copilot Watch Me | A + B，或 F + B | 2–6 周 | `genres/07-hybrid-people-ui.md` |
| 8 | AI 生成短片 | 有或无 | 视频模型 | 让 AI 的质感成为创意的一部分 | Kalshi NBA Finals、Coca-Cola Holidays Are Coming | A | 数天–2 周 | `genres/08-ai-generated.md` |
| 9 | 真实的人：证言 / 纪录 / 创作者 / 创始人 | 弱 | 实拍真人 | 让真实的人替你说 | Slack 客户系列、TikTok 创作者内容 | D + B 包装 | 1–4 周 | `genres/09-real-people.md` |

周期是行业常见量级，用来比较，不是报价。制作路径见 `09-production-and-assembly.md`。

## 怎么选（按顺序问）

1. **看完要观众做什么？** 理解一个新概念 → 3 或 5；相信 → 9 或 1；喜欢、记住品牌 → 1、2、6；试用新功能 → 4（可加 7）；制造话题、追热点 → 8 或 6。
2. **有没有一个"人"的故事？** 有 → 1、2、5、7；没有 → 3、4、6。
3. **产品是软件吗？** 是 → 优先 5、7、4，界面本身就是最强的证据；硬件 → 4 的 3D 揭晓，或 1。
4. **受众国际化吗？** 是 → 避免只有一个写实主角：2（风格化）、5（无人）、6、7（风格化人物）。
5. **预算和周期？** 低 → 4、5、6（代码渲染，零生成额度）或 8；高 → 1、2。
6. **在哪看？** 信息流（TikTok、Reels）→ 竖版、前 3 秒给出主张、字幕、创作者口吻（9）；官网首页 → 3、4；发布会大屏 → 4、6；内部推广 → 5、7、9。

一组投放可以混片种：主片用 7，15 秒裁切版用 6，演示用 4。先定主片，再从主片的分镜里规划裁切版。

## 片种和创意透镜的搭配

| 片种 | 常配的透镜（`02-insight-and-ideation.md`） |
| --- | --- |
| 1 真人剧情 | 伪纪录片、反差、倒计时 |
| 2 角色剧情 | 物件或吉祥物的视角、夸张隐喻 |
| 3 解说动画 | "如果没有它"、平行世界 |
| 4 发布片 | 误导与揭晓、一镜到底 |
| 5 屏幕叙事 | 一天中的一段、倒计时、误导与揭晓 |
| 6 动态文字 | 重复与升级、群像蒙太奇 |
| 7 人物 + 浮层 | 一天中的一段、重复与升级 |
| 8 AI 生成 | 夸张隐喻、群像蒙太奇 |
| 9 真实的人 | 平行世界（以前 / 现在） |

## 片种专项质量门（加在通用评分卡之上，细则见各片种文件）

- **有人物的片种（1、2、7、8）**：动作自然、避开对口型、选角符合受众。
- **界面类（4、5、7）**：界面真实或标注"演示数据"；数字前后一致；每屏新信息读得完（英文约 3 词/秒、中文约 6 字/秒留停留时间）。
- **AI 类（2、7、8）**：按发布地规定加 AI 生成标识；不用写实人脸冒充真人；不让 AI 替人做最有感情的那件事。
- **证言类（9）**：本人书面同意、数据脱敏、说的是真话。

## 公开案例里的教训

- **AI 产品广告的雷区**：Google 的 Dear Sydney（2024）让 Gemini 替小女孩给偶像写信，播出约一周后撤下；同年 Apple 的 Crush! 也道歉下架。AI 接走重复和琐碎，判断和心意留给人。
- **证据要经得起推敲**：苹果"用 iPhone 拍"的春节短片，前两部被质疑画面依赖大量专业附件，后几年改为更坦诚的直出画面。演示数据要标"演示"，不能把剪辑过的效果说成实时。
- **AI 生成的反弹**：Coca-Cola 2024 年用 AI 重做经典圣诞广告，被批"没有灵魂"、有恐怖谷感；2025 年改成以动物为主。写实人脸和重做经典的风险最高。
- **AI 生成内容标识**：中国《人工智能生成合成内容标识办法》自 2025 年 9 月 1 日起施行，AI 生成的视频需要显式标识（文字、声音或图形）和隐式标识（元数据），平台会核验。发布前确定标识放在哪。

## 来源

- Apple The Underdogs：https://www.selfstorming.com/tools/libraries/campaigns/the-underdogs ，https://campaignasia.com/video/apples-ad-follows-underdogs-to-thailand-to-please-client-demands/497295
- Slack × Sandwich：https://sandwich.co/clients/slack
- Chipotle The Scarecrow：https://observatorynew.squarespace.com/work/the-scarecrow
- Apple Share Your Gifts：https://www.thedrum.com/news/2018/11/20/apple-leads-integrated-christmas-push-with-cosy-stop-motioncgi-short
- Dropbox × Common Craft：https://www.commoncraft.com/blog?page=37
- 发布片分类（Oura、Linear、Raycast、Figma Motion、Dyson、Meta Quest、Duolingo Chess、rabbit r1、Humane）：https://www.moonb.io/blog/product-launch-video
- Google Parisian Love：https://money.cnn.com/2010/02/08/technology/google_superbowl_ad/
- Screenlife 规则：https://en.wikipedia.org/wiki/Screenlife
- 动态文字案例与生产顺序：https://www.moonb.io/blog/kinetic-typography ，Verizon 5G：https://lovethework.com/work-awards/campaigns/verizon-5g-launch-726742
- Microsoft Copilot Watch Me：https://shots.net/news/view/panay-films-launch-watch-me-for-microsoft-copilot
- Kalshi：https://www.npr.org/2025/06/23/nx-s1-5432712/ai-video-ad-kalshi-advertising-nba-finals
- Coca-Cola：https://www.nbcnews.com/news/amp/rcna180665 ，https://www.hollywoodreporter.com/business/digital/coke-new-ai-holiday-ad-video-1236416491/
- Dear Sydney：https://www.axios.com/2024/08/02/olympics-google-gemini-ad-dear-sydney
- 苹果春节短片：https://www.huxiu.com/article/335658.html
- AI 生成内容标识办法：https://www.news.cn/digital/20250902/d08b592223954340af8c02ac3d7161e1/c.html
- TikTok Creative Codes：https://ads.tiktok.com/business/en/blog/creative-best-practices-top-performing-ads/
