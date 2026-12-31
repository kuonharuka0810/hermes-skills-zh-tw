# Simplified-only character sets (for grep scans)

Vetted for Traditional-Chinese text QA. Adjust `--include` globs to the project's
file types; exclude `__pycache__`, archives, and SHA-frozen/protected directories.

## Core class (high-confidence simplified-only)

Paste directly into a grep bracket expression:

```
为乐书买乱争亏亚产亲亿仅从仑偿个们传侧侦俩仓页顶项顺须顾顿颁频题颜额风飞马鸟鸡龙龄齿简说读写问间门闭开关检验测试实现发变让设请规则导总给结难见观虽寻旧显认销预数别图执业经统类审独运载报证当众备笔处务学冻冲决况净
```

No character in either set can be encoded in Big5, so none of them belongs in ordinary
Traditional Chinese text.

## Extended set (rescan after a clean core pass)

Character sets are never complete; run this second sweep to catch misses:

```
这还进违连过该详语误调谈谢负财责败账货质费资赏赔赛赞赢边达迁邮邻键长闪闹闻阀阅队阳阵阶际陆陈险随隐雾头卖医历压双号启员围国圆块坚坛够夺奖妈
```

## Check-context glyphs (never bulk-replace)

Valid in traditional with a different meaning — judge each hit by usage:

| Glyph | Traditional meaning | Simplified meaning |
|---|---|---|
| 云 | "to say" | cloud (雲) |
| 准 | to permit (准許、核准) | accurate, standard (準) |
| 与 | variant glyph | and, give (與) |
| 价 | archaic | price (價) |
| 复 | variant glyph | again, reply (復、複) |
| 听 | archaic | listen (聽) |
| 体 | variant glyph | body (體) |
| 参 | star/motion verb | participate, ginseng (參) |
| 里 | village, a measure | inside (裡) |
| 后 | empress, sovereign | after (後) |
| 余 | "I" (classical) | remainder (餘) |

## Never include in the scan class

Glyphs identical in both scripts — they match correct traditional text and create
false positives: 算 (計算), 致 (一致), 等, 者, 同, 道, 可, 期, 都, 要, 前, 後…
A broad class mixing shared glyphs into a "simplified" scan buries the real hits.

## Recipes

Scan:

```bash
grep -rnoE "[CORE_CLASS]" --include="*.md" --include="*.json" --include="*.py" --include="*.csv" . \
  | grep -v "__pycache__" || echo "clean"
```

Count reconciliation after replacement:

- Residual: rescan with core + extended → 0 hits.
- Arithmetic: new traditional count = old traditional count + replacement count
  (e.g. 33 existing 簡 + 154 replaced = 187). A mismatch means a miss or double-apply.
