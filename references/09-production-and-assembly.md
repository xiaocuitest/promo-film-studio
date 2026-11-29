# 09 · 制作路径与合成

## 1. 选制作路径（可以混用）
| 路径 | 适合 | 素材从哪来 | 风险 |
| --- | --- | --- | --- |
| A · AI 人物镜头 + 界面浮层 | 有人物和情节 | 视频生成服务（见 08） | 角色一致性、动作自然度、额度 |
| B · 动态图形 / 界面动画 | 功能发布、讲解 | 合成页里直接画 | 容易变成 PPT，需要有故事 |
| C · 屏幕录制 + 标注 | 教程、演示 | 录屏 | 节奏拖，要大胆删和放大 |
| D · 现成实拍 | 用户已有素材 | 用户提供 | 素材不贴合脚本，先对照脚本挑镜头 |
| E · 动态文字 / 海报式 | 社媒、预告 | 合成页里直接画 | 文字太多，一屏一个意思 |
| F · 实拍（外包或自拍） | 真人剧情、证言、创始人发布 | 摄制组 | 周期长、改不了；界面一律后期合成 |
| G · 3D 渲染 | 硬件揭晓、3D 角色 | Blender / three.js 帧序列 | 渲染时间；材质和品牌色要对齐 brand kit |

屏幕叙事（片种 5）走路径 B，起点是 `templates/screenlife_template.html`：屏幕舞台、`camAt(t)` 光标即镜头、`typeAt()` 打字引擎（犹豫、删改、拼错纠正）、消息与通知、时钟跳转。

## 2. 确定性合成页
整片是一个网页，`window.renderAt(t)` 是时间的纯函数，`renderAtAsync(t)` 会等图片解码完。好处：任何一帧都能单独画出来；静帧检查和成片完全一致；改一处只重渲那几秒；界面浮层直接用品牌 CSS。模板：`templates/film_template.html`。

图层从下到上：素材帧（plates）→ 片尾 → 界面浮层 → 吉祥物 → 片名 → 遮幅黑边（可选，上下各 138px，可视区 y 138–942）→ 字幕 → 颗粒。

### 时间线
- `SC = {S1:[0,5], S2:[5,10], …, END:[…]}`：场景时钟。浮层、吉祥物、字幕都按**全片秒数**写。
- **先把声音放上时间线**（每句台词或旁白的起点和时长），再排画面。
- 以硬切为主；跨场景的跳转配一个音效；声音可以跨过剪辑点（J-cut / L-cut）。

### 素材配置（plate）
```js
S3:{f:'S3', dy:-100, o:[1690,780], s:[1.02,1.10], src:t=>.9+(t-28.2)*.55, fx:t=>[.2*bell(t,31,33.8),0]}
```
- `f` 帧目录（24fps）；`src(t)` 返回素材里的秒数，可以跳段、可以把同一条素材的不同片段用在两处。
- `dy` 上下平移，让脸和落脚点留在安全区。
- `o` 推镜原点，设在吉祥物或焦点的位置，推镜时焦点不漂；`s` 缩放区间（慢推 1.0 → 1.07；插入镜头可以放大到 1.2 以上）。
- `fx` 返回 [压暗, 模糊]，用于开关灯、焦点转移、淡入。
- `zp(id, t, x, y)` 把素材坐标换成屏幕坐标，贴在场景里的东西（吉祥物、小道具、徽章）都要用它跟随推镜。

### 吉祥物（可选）
`mascotSVG(prefix)` 生成 SVG，`setMascot(el, state)` 每帧设置姿态。模板 `templates/mascot_template.js` 是一个通用的果冻小角色，换成自己的形象时保留同样的接口。
- state：`x, y`（脚底锚点）、`k` 缩放、`rot sx sy`、`lookX lookY`、`closed happy blush wide mouth ex`、`hands:{L:[x,y,rot,s], R:[…]}`、`prop:{type,x,y,s,r,op}`、`hat hatY hatRot`。
- 动作用小工具拼：`hop` 跳到某点、`walk` 走、`landSq` 落地回弹、`tri`/`bell` 一次性动作曲线。
- 每个镜头写一个函数：入场 → 和人物同步的那一下 → 小表情 → 退场。
- 落脚点从真实帧里量，站在实际的表面上（桌面、手机、书架）。
- 道具也用品牌色。

### 浮层动画
每个组件只创建一次，在 `overlays(t)` 里按时间设置透明度和位移：入场 0.25–0.35 秒 ease-out，退场 0.15–0.2 秒；回弹效果只给小东西（标签、勾、按钮）。高度会变的面板，按已出现的子元素平滑插值高度。

## 3. 检查与渲染
```bash
python3 scripts/stills.py film.html 1.0 7.3 12.3 … --grid       # 关键时刻静帧 + 拼图 + 安全区标尺
python3 scripts/brand_lint.py brandkit.json film.html mascot.js
python3 scripts/render.py film.html 53.6 --jobs=2                # 30fps，4 秒一段，并行
python3 scripts/render.py film.html 53.6 --only=x08,x09          # 只重渲改动的段
python3 scripts/render.py film.html 53.6 --mux=out/mix.wav --name=film_v2.mp4   # 拼接 + 混音 + 720p 预览
```
静帧看什么：脸有没有被挡、浮层有没有压到上下文条或字幕、吉祥物站稳没有、文字有没有溢出换行、颜色是不是品牌的。

## 4. 换上高清素材
`extract_frames.py shots/S4_final_1.mp4 frames/S4` 覆盖草稿帧；动作一致时时间线不用改，只复查平移量和落脚点，然后全片重渲。

## 5. 竖版 9:16
不要直接裁横版。人物居中重新构图（或单独生成竖版镜头），浮层改成上下堆叠，字幕和浮层避开平台界面占用的底部和右侧区域。

## 动态分镜（animatic）
真实镜头还不存在时（真人实拍、CG、AI 生成、真实用户证言），先做动态分镜：`templates/animatic_template.html` + `templates/animatic_kit.js`。
- 素描线人物和道具：`fig({x,y,s,f,pose,face,hair,look,bubble})`、`desk`、`laptop`、`chair`、`clock`、`win`、`floor`、`plant`。
- 一格一镜：`panelHTML(id, svg, label, extra)`，`pcam()` 做缓推，`BADGE` 角标，`scenes()` 切格。
- 界面插入按最终品牌样式画；临时人声用 `vo(id,t)` 登记，`export_events.py --vo=cues.json` 导出给 `mix.py`。
- 音效事件用 `ev(t,kind)`，切格用 `cut`。
- 分镜也要过质量门：静帧查遮挡、字幕、溢出；节奏落在整小节上；关键时刻停够。

