# promo-film-studio

把品牌片、产品宣传片、功能发布、讲解片、社媒短片做好的 agent skill。适用于任何行业、任何产品，也不限于某一种画面形式。

先定**片种**（九类：真人剧情、3D 角色、解说动画、发布片、屏幕叙事、动态文字、人物 + 浮层、AI 生成、真实的人，每类有公开案例、骨架和专项质量门），再做前半段：**brief → 洞察 → 创意 → 结构与脚本 → 口号**。每一步都有评分卡和红队审读把关，不合格不往下走。后半段把好想法做出来：brand kit / UI kit、风格帧与分镜，再选一条制作路径（AI 人物镜头、动态图形、录屏、实拍素材、动态文字），最后是声音、渲染和交付。

## 在不同 agent 里使用
| Agent | 怎么装 |
| --- | --- |
| Claude Code | 把仓库放到 `~/.claude/skills/promo-film-studio/`（或项目的 `.claude/skills/`） |
| claude.ai | 把 `SKILL.md` 保存为技能；需要脚本时把仓库作为项目文件提供 |
| Codex / 其他 agent | 把仓库放进工作目录，在 AGENTS.md 或系统提示里写："做视频时先读 promo-film-studio/SKILL.md，按里面的阶段执行；细节在 references/，脚本在 scripts/" |

## 目录
```
SKILL.md                     入口：八条原则、流程、每个阶段的要点
references/
  00-genres.md                 片种：两条轴、九个片种速查、怎么选、公开案例里的教训
  genres/01…09-*.md            每个片种一份：参考案例、骨架、写作要点、制作方式、专项质量门、常见坑
  01-brief.md                  Brief 七问、怎么问、收材料
  02-insight-and-ideation.md   洞察写法、12 种创意透镜、创意 slate、给用户的前 3 个
  03-story-structures.md       结构库（一天中的一段、重复与升级、误导与揭晓、平行世界、倒计时、讲解片、群像）与时长规格
  04-script-craft.md           节拍表、双栏 AV 脚本、钩子、台词、旁白、产品出场、结尾、删改、反模式
  05-taglines.md               口号的六个来源、五项测试、按轮交付
  06-quality-gates.md          创意 / 脚本评分卡、红队审读、常见病、成片 QC、项目学习记录
  07-brand-and-ui-kit.md       从 token / 代码 / 截图提取 brand kit，UI 组件浮层，brand lint
  08-visual-development.md     风格帧、角色、分镜、AI 镜头提示词、草稿→高清、额度与密钥安全、服务适配
  09-production-and-assembly.md 五条制作路径、确定性合成页、素材配置、吉祥物、静帧检查、渲染、竖版
  10-sound.md                  配音、合成音效、配乐、混音
  11-delivery-and-iteration.md 交付物、改动成本、反馈处理、系列片
templates/
  creative_brief.md  idea_slate.md  av_script.md  scorecard.md  storyboard_template.md  learnings.md
  screenlife_template.html     屏幕叙事骨架：光标即镜头、打字引擎（犹豫、删改）、助手回复流式出现、通知、时钟跳转、事件导出
  animatic_template.html       动态分镜骨架（实拍 / CG / AI 生成 / 证言片拍之前先预演）：一格一镜、素描人物与道具、标签条、ANIMATIC 角标、临时人声
  animatic_kit.js              动态分镜工具：fig() 人物姿势、道具、panelHTML / pcam / BADGE、ev() / vo() 事件、打字引擎、字幕、片尾
  film_template.html           合成页骨架（素材、浮层组件、吉祥物、字幕、片名、片尾；颜色字重全部取自 brand.css）
  mascot_template.js           通用吉祥物（mascotSVG / setMascot 接口），换成自己的形象时保留接口
  project.example.json         AI 镜头项目（角色、镜头、风格段、结尾段）
  ark_config.example.json  elevenlabs_config.example.json   Key 留空的配置样例
scripts/
  brandkit_from_tokens.py      token / CSS → brandkit.json + brand.css（按视频尺度换算）
  brand_lint.py                渲染前检查颜色、字重、圆角是否出自 brand kit
  ark_gen.py                   AI 镜头适配器（火山方舟）：角色设定图、草稿、升高清、额度记账、重复名检查、--dry-run
  extract_frames.py            视频 → 24fps 帧 + 带时间戳的接触表
  stills.py                    关键时刻静帧 + 拼图（--grid 安全区标尺）
  render.py                    分段并行渲染、只重渲改动段、混音合成 + 720p 预览
  tts_kokoro.py                免费离线多语言配音（日语走 misaki 音素）
  tts_elevenlabs.py            ElevenLabs 配音
  sfx_lib.py                   合成音效与配乐（含键盘、钢琴、鼓组、808、上升音），分 stem 输出
  export_events.py             导出合成页里的 window.__EVENTS（按键、点击、消息、通知）
  sfx_events.py                事件 → 音效 stem，声音落在准确的那一帧
  mix.py                       台词上时间线、人声出现时压低音乐、电平表
examples/
  ledgerly/                    虚构 B2B 产品的 45 秒片：完整创意链路 + 品牌 token
  fern/                        虚构消费品的 15 秒竖版：无人物、纯合成
```

## 依赖
Python 3（numpy、scipy、soundfile、pillow、playwright + Chromium）、ffmpeg、curl。配音可选：kokoro-onnx + misaki[ja]（模型文件 kokoro-v1.0.onnx、voices-v1.0.bin）。字体：Inter + Noto Sans CJK。

## 快速开始
```bash
python3 scripts/brandkit_from_tokens.py path/to/tokens.json --out=brandkit.json --css=brand.css
cp templates/film_template.html film.html && cp templates/mascot_template.js mascot.js
python3 scripts/stills.py film.html 2 6.8 12.5 --grid
python3 scripts/brand_lint.py brandkit.json film.html mascot.js
python3 scripts/render.py film.html 14 --jobs=2
```

屏幕叙事：
```bash
cp templates/screenlife_template.html film.html      # 改 DEMO 段里的输入剧本
python3 scripts/export_events.py film.html          # → events.json
(cd scripts && python3 sfx_events.py ../events.json 20 --out=../out_audio)
```

动态分镜：
```bash
cp templates/animatic_template.html templates/animatic_kit.js .    # 改 P 数组里的镜头
python3 scripts/export_events.py animatic_template.html --vo=cues.json   # 事件 + 临时人声
python3 scripts/sfx_events.py events.json 14 --out=out_audio && python3 scripts/mix.py cues.json out_audio/mix.wav --fx=out_audio/fx.wav --music=out_audio/music.wav
```

## 安全
生成服务的 API Key 只放在本地配置文件里（`*_config.json` 已被 `.gitignore` 排除）。脚本不会打印 Key、不写日志、不放进命令行参数。不要把 Key 粘贴到对话里。
