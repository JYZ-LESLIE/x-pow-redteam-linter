# x-pow-redteam-linter

专治 AI 写作 Agent「自己出题自己打 99 分（Goodhart's Law）」的确定性红队审稿器 + **X (Twitter) 280 权重中英文折叠线物理模拟器**（附 Claude Code / Cursor / Antigravity 即插即用 `SKILL.md`）。

## 解决什么痛点？

让大模型自己写推文再自己审稿，极易退化成微商引流腔（*“评论留XX自动发你”*）、AI 总结套话（*“值得注意的是/总而言之”*），或者卡在 **X 平台 `275–339` 字符权重的死亡折叠区**（前面铺垫全露，偏偏把最后一句核心结论或互动提问截断进 `显示更多`）。

`pow_linter.py` 用 200 行零依赖 Python 做四道硬拦截：
1. **X `280` 权重折叠线精确切片**（`ASCII=1`, `汉字/Emoji=2`, `URL=23`）：直观打印 `above_fold_preview` 与被折叠隐藏的 `below_fold_hidden`；
2. **微商讨饭口令 & AI 腔一票否决（Hard Veto -> `0` 分）**；
3. **历史语料 3-gram Jaccard 查重（`>0.24` 直接拦截防车轱辘话复读）**；
4. **Proof-of-Work 硬核颗粒度计分**（检测真实命令参数、路径、报错码、实测金额与同行探讨提问）。

## 快速使用

```bash
git clone https://github.com/JYZ-LESLIE/x-pow-redteam-linter.git
cd x-pow-redteam-linter

# 查看「微商引流废话 (0分拦截)」vs「真极客踩坑帖 (高分通过)」对比演示
python3 pow_linter.py --demo

# 审查你的草稿并和历史已发目录查重
python3 pow_linter.py draft.md --corpus ./published_posts/
```

作为 Agent Skill 安装只需将本仓库放入 `~/.agents/skills/x-pow-redteam-linter/` 或 `.claude/skills/`。

## License

MIT
