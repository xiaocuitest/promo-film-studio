# 范例

两个虚构品牌的完整创意链路，用来示范每个阶段应该交出什么、质量门怎么用。品牌都是虚构的，替换成真实项目时保留同样的文档结构。

| 范例 | 规格 | 结构 | 制作路径 | 看点 |
| --- | --- | --- | --- | --- |
| `ledgerly/` 《月底》 | 45 秒 16:9 + 15 秒竖版 | 一天中的一段 + 回扣 | A（AI 人物）+ B（界面浮层） | brief → 洞察 → 10 个创意打分 → 节拍表 → 红队改稿 → 两轮口号 → 评分 → 制作计划；附 brand token 与生成的 brand kit |
| `fern/` 《我没事》 | 15 秒 9:16 | 重复与升级（压缩版） | B + E（纯合成） | 短竖版怎么抢第一秒；没有人物也能讲故事 |

快速试跑合成模板（使用 Ledgerly 的品牌）：
```bash
mkdir demo && cd demo
cp ../templates/film_template.html film.html && cp ../templates/mascot_template.js mascot.js && cp ../examples/ledgerly/brand.css .
python3 ../scripts/stills.py film.html 2 6.8 12.5 --grid
python3 ../scripts/brand_lint.py ../examples/ledgerly/brandkit.json film.html mascot.js
```
