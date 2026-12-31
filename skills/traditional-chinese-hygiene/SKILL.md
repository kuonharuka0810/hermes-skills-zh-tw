---
name: traditional-chinese-hygiene
description: "Use when writing or auditing Traditional Chinese text files."
version: 1.0.0
author: kuonharuka0810
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [chinese, traditional, simplified, qa]
---

# Traditional Chinese Text Hygiene

For text that must be Traditional Chinese (Taiwan). Simplified-only characters that slip into files are defects: scan, fix, verify by count. This skill is the QA pass for Chinese text on disk.

## When to use

- Producing or editing any Chinese deliverable (md, json, csv, py, html) in Traditional Chinese.
- Touching existing Chinese text of unknown provenance.
- User reports 簡體字, or you find one anywhere in a deliverable — including in your own new edits.

## Always-on rules

1. **Scan class = simplified-only glyphs.** Never include glyphs identical in both scripts (算、致、等…) or valid in both — they match correct traditional text and flood hits. Vetted classes: `references/simplified-char-set.md`.
2. **Char sets are never complete.** After a clean pass, rescan with the extended set; also scan text you newly wrote this session — revision notes have introduced fresh simplified characters. Scan every freshly written deliverable and every index/note patch immediately after writing and before delivering the reply: composition from web sources is the dominant leak path, not legacy text.
3. **Verify hits in context before replacing.** Some glyphs are valid traditional used differently (云 "to say" vs 雲 "cloud"). Judge by usage, not glyph alone.
4. **Bulk replacement is byte-exact:** read bytes → decode utf-8 → `str.replace` → encode → write bytes. Preserves CRLF; never `sed -i` or text-mode rewrite.
5. **Generated files get fixed at the source** (data file / generator), then re-rendered. Direct edits to rendered output are overwritten on the next render.
6. **SHA-verified / historical artifacts are not touched** (restored originals, frozen demos, checksum-recorded copies). Report their state; ask before changing them.
7. **Global replacement across many files needs approval:** report the count and file list, wait for the go-ahead. Never normalize existing content unilaterally.
8. **Reconcile counts after replacement:** simplified-only residual = 0, and new traditional count = old count + replacements. A mismatch means a miss or a double-apply.
9. **Deliverables contain zero simplified characters — including inside "before" quotations** in errata or revision notes. Rephrase instead of quoting the defective form.
10. **Rerun the project's own validators/tests** after editing data sources or generators.

## Procedure

1. Scan with the core class (recipe in `references/simplified-char-set.md`); exclude `__pycache__`, binaries, and protected-artifact directories.
2. Read each hit with context; classify defect vs valid traditional usage.
3. If the scope is large: report count + file list, get approval before touching anything.
4. Replace byte-exact per file; record per-file counts.
5. Re-render generated views from source.
6. Rescan with the extended set; reconcile counts; rerun validators/tests.
7. Report: per-file counts, residual = 0, excluded artifacts and why.

## Replacement recipe

```python
data = open(path, "rb").read()
text = data.decode("utf-8")
n = text.count("简")
if n:
    open(path, "wb").write(text.replace("简", "簡").encode("utf-8"))
```

## Pitfalls

- **Broad char class with shared glyphs** — an early attempt matched 算/致 inside correct words (計算、一致); the class must be simplified-only.
- **One char set treated as complete** — 简 was missed by a 60-glyph set and found only on a broader rescan; always rescan and check newly written text.
- **Editing generated files directly** — the next render overwrites them; fix the source instead.
- **Text-mode rewrite of CRLF files** — normalizes line endings; use byte I/O.
- **Quoting the simplified form in revision notes** — reintroduces the defect into the file being cleaned.
- **Composition-time leak from simplified sources** — adapting search snippets, course/book/product titles, or competitor names from simplified-Chinese results carries glyphs like 关/键/障/碍/个/说/书 into otherwise-correct traditional text; the leak survives the first clean scan of old files because it lives in the new prose. Convert before pasting, and scan new files (plus index patch entries) before delivery.
