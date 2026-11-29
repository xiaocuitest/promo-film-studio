# 10 · 配音、音效、配乐、混音

## 1. 配音
观众对假声音非常敏感。先各出一段试音让用户挑：

| 方案 | 适合 | 用法 |
| --- | --- | --- |
| ElevenLabs（付费） | 最自然的英文旁白和对白 | `scripts/tts_elevenlabs.py`，Key 放本地配置 |
| Kokoro（免费、离线） | 多语言对白、快速迭代 | `scripts/tts_kokoro.py lines.json vo --audition` |
| 真人录音 | 品牌主旁白、发布会 | 给脚本和时长，录完放进时间线 |

Kokoro 的经验：
- 英文女声 `af_heart`、`af_bella`，日语男声 `jm_kumo`，法语 `ff_siwis`，巴西葡语 `pf_dora`，西语 `ef_dora`。
- 日语必须先用 misaki 转成音素（espeak 读日语不可用）；英文缩写写成假名读法。
- 每句会输出时长。用 `speed`（0.9–1.15）卡进节拍，不要为了塞台词去改画面。

系列片的主角用同一个声音，口号也由她来念。把所有对白拼成一个试听文件发给用户（`--audition`）。

## 2. 音效（`scripts/sfx_lib.py`，全部合成，没有版权问题）
| 事件 | 声音 |
| --- | --- |
| 卡片 / 气泡出现 | `pop` / `bloop` |
| 移动、转场 | `whoosh` |
| 正在输入、数字滚动 | `patter` / `roll` |
| 完成、勾选 | 两三个音的 `chime` |
| 敲击 | `knock(glass=True/False)` |
| 闹钟 | `alarm` |
| 嘘、可爱的哈欠 | `shh` / `squeak` |
| 环境 | 每个场景一层 `ambience`（低通噪声），室内夜景更暗更轻 |

## 3. 配乐
- 一个主题动机（例如 C–G–Am–F 的一个短句），换音色做变体：白天用马林巴律动，夜里用八音盒，紧张段用稀疏的长音铺底。
- **刻意的静音**：喜剧点和决策点把音乐停掉，只留一个细小的声音（钟表滴答），这是剪辑里的重音。
- 片尾用主题的完整版本收束，配合口号出现的时刻。
- 音效和音乐分成两个 stem 输出，方便混音时分别处理。

## 4. 混音
```bash
python3 scripts/mix.py cues.json out/mix.wav      # cues: [{"file","t","pan"}]
```
- 人声出现时音乐压低约 60%，音效压低约 25%（350 毫秒平滑）。
- 对话中的角色可以轻微左右声像，主角居中。
- 成片响度 −16 LUFS，真峰值 ≤ −1.5 dBTP，AAC 192k / 48kHz（`render.py --mux` 里完成）。
- 混完看每 2 秒的电平表：除了刻意的静音，不应该有大起大落。

## 事件驱动的音效（屏幕叙事、界面片）
合成页在建时间线时把每个按键、点击、消息、通知、时钟跳转记进 `window.__EVENTS`（`{t, k}`）。`scripts/export_events.py film.html` 导出成 `events.json`，`scripts/sfx_events.py events.json DUR` 按调色板生成音效 stem：键盘声来自打字引擎本身，所以声音和字一起出现，改了打字节奏重新导出即可。配乐另写（`sfx_lib.piano / pad / mbox`），屏幕叙事的配乐要克制：打字时几乎不放音乐，情绪点只给一个和弦。


## 响度与真峰值（成片出口）
- `render.py --mux` 用两遍 loudnorm：先测量，再按测量值线性归一到 −16 LUFS，后接限幅器；编码后自动测真峰值，超过 −1.4 dBTP 就留更多余量重做一次。
- 有刻意静音的片子（宣言片停半小节、片尾留白）单遍 loudnorm 会偏轻 1–2 LU；按键声这类尖峰会让 AAC 真峰值冒上去。两种情况现在脚本都会自动处理，交付前仍用 `ffmpeg -i film.mp4 -af ebur128=peak=true -f null -` 看一眼。
- 临时人声：页面里用 `vo(id, t)` 登记，`export_events.py film.html --vo=cues.json` 导出，直接喂给 `mix.py`。
