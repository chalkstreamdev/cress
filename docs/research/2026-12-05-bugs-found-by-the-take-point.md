# Three bugs found while building The Take Point

- **Date:** 2026-12-05
- **Status:** Fixed — released in cress v0.5.1 on 2026-12-06. Each fix has tests and a CHANGELOG entry. The Take Point can now drop its three workarounds
- **Scope:** Three cress v0.5.0 bugs that the first cress site outside the Chalkstream products found on 2026-12-05: a dependency range that installs a breaking mistune, URL fragments read as inline tags, and empty folders left in the output
- **Related:**
  - [`../../../chalkstream.dev/docs/plans/2026-12-05-the-take-point-build-and-launch.md`](../../../chalkstream.dev/docs/plans/2026-12-05-the-take-point-build-and-launch.md) — the build that found them (Task 3, deviations)
  - [`../../../thetakepoint/CLAUDE.md`](../../../thetakepoint/CLAUDE.md) — § Commands: the install that works around bug 1
  - [`../../../thetakepoint/docs/publishing.md`](../../../thetakepoint/docs/publishing.md) — the writer's gotcha for bug 2
  - [`../../../thetakepoint/docs/deployment.md`](../../../thetakepoint/docs/deployment.md) — the deploy step that works around bug 3

## Summary

| Bug | Effect | Severity | Fix in brief |
|---|---|---|---|
| 1. mistune range | A fresh `uv tool install` builds no page that has a block quote | High: every new install outside the lock file breaks | Unpack the new return value, or cap `mistune<3.3` |
| 2. Fragments as tags | A link such as `…/manual/#import` gives the post the tag `import` | Medium: wrong tag pages, silently | Strip links and URLs before the tag scan |
| 3. Empty folders | A build deletes stale files but can leave their empty parent folder | Low: an empty folder only | Prune every ancestor folder, not only the direct parent |

Each section below gives the cause, the evidence and the fix. All three were checked against the source on 2026-12-05, at commit `f828220`. Each section ends with the fix that was made on 2026-12-06.

## 1. `mistune>=3.2.0` installs a mistune that crashes on block quotes

**Symptom.** `cress build` fails on any post with a block quote or a callout:

```
ValueError: too many values to unpack (expected 2)
```

The traceback ends in `_parse_block_quote_or_callout` in `src/cress/render.py`.

**Cause.** That function calls mistune's `BlockParser.extract_block_quote` and unpacks two values: `text, end_pos = block.extract_block_quote(m, state)`. mistune 3.3.0 added a third return value. The return annotations, read from each version on 2026-12-05:

| mistune | `extract_block_quote` returns |
|---|---|
| 3.2.0, 3.2.1 | `Tuple[str, int \| None]` |
| 3.3.0, 3.3.1, 3.4.0 | `Tuple[str, int \| None, Set[int]]` — the third value is `lazy_line_starts` |

`pyproject.toml` allows `mistune>=3.2.0`, and `uv.lock` holds 3.2.0. The tests use the lock, so they pass. An install that does not use the lock takes the newest mistune and breaks. The README's `uv tool install` is such an install.

**Workaround in use.** The Take Point installs cress with the lock as constraints:

```bash
uv export --project ../cress --frozen --no-hashes --no-dev --no-emit-project -o /tmp/cress-constraints.txt
uv tool install --force --editable ../cress -c /tmp/cress-constraints.txt
```

**Fix options.**

1. **Recommended: support both shapes.** Take the first two values (`text, end_pos = result[0], result[1]`), and pass the lazy line starts on where mistune's own `parse_block_quote` uses them. Read mistune 3.3.0's `parse_block_quote` first: the third value may change how lazy continuation lines parse inside a quote. Add a test that runs against the newest mistune, and raise the range to `mistune>=3.2.0,<4`.
2. **Quick: cap the range.** `mistune>=3.2.0,<3.3`. This stops the crash today, but holds cress on an old mistune.

Either way, a CI job that installs without the lock (`uv pip install .` with the newest dependencies) would have caught this.

**Fixed.** The fix took neither option exactly. Support for both shapes needs type ignores, because mistune 3.2 has no `lazy_line_starts` argument on `child_state`. So cress now needs `mistune>=3.3.0,<4`, and `uv.lock` holds 3.4.0. `_parse_block_quote_or_callout` unpacks three values and passes the lazy line starts to the child state. A callout shifts each offset by the length of its `[!type]` marker line, because its body starts after that line. Two tests in `tests/test_render.py` fail if the lazy line starts are not passed on. A new `latest-deps` job in `.github/workflows/ci.yml` runs the tests with `uv sync --upgrade`.

## 2. A link's `#fragment` becomes an inline tag

**Symptom.** A post body with `[the manual](https://backgammondb.com/manual/#import)` gets the tag `import`. The tag appears on the post, gets a tag page, and goes into the index.

**Cause.** `_extract_inline_tags` in `src/cress/post.py` removes fenced code, inline code and ATX headings, then matches `_INLINE_TAG_RE = re.compile(r"(?<!\w)#([A-Za-z][\w-]*)")`. The lookbehind only rejects a word character before `#`. In `/#import`, the character before `#` is `/`, so the pattern matches. Link targets, autolinks and bare URLs are not removed before the scan.

A fragment after a word character, such as `page#import`, does not match. So the bug hits only a fragment after `/`, `?`, `=` or another non-word character, which is the common form for a section of a page.

**Workaround in use.** The Take Point's `docs/publishing.md` tells the writer not to link to a fragment after `/` until this is fixed.

**Fix.** Before the scan, remove Markdown link targets (`](…)`), reference definitions (`[id]: …`), autolinks (`<https://…>`) and bare URLs. A narrower option is to widen the lookbehind to `(?<![\w/?=&])`, but that leaves other URL shapes open. Add tests for each link form, and one that a real `#tag` after a space still counts.

**Fixed.** `_extract_inline_tags` now removes link targets, reference definitions, autolinks, bare URLs and wikilinks before the scan. Wikilinks were a fourth case of the same bug: `[[#Heading]]` gave the tag `Heading`. `tests/test_post.py` covers each form, and a real `#tag` after a link still counts.

## 3. A rebuild leaves the empty parent folder of a stale file

**Symptom.** Build a vault with a draft post, then build again with `--no-drafts`. The draft's page is deleted, but an empty `_drafts/` folder stays in the output.

**Cause.** `write_outputs` in `src/cress/manifest.py` deletes each stale file and then calls `_prune_empty_dirs` with `path_to_walk(...)` for each old file. `path_to_walk` returns only the file's direct parent. For `_drafts/2740911e-slug/index.html`, the candidate is `_drafts/2740911e-slug/`, which is removed. `_drafts/` is never a candidate, so it stays, empty.

The manifest works as documented for files: no stale file survived the test. Only folders two or more levels above a stale file stay behind.

**Effect.** Small, but a deploy that copies the output folder copies the empty folder too. The Take Point's check fails a build that has a `_drafts/` folder, so it found this.

**Workaround in use.** The Take Point's `scripts/deploy.sh` empties `dist/` before each build.

**Fix.** Make every ancestor of a stale file, up to the output folder, a candidate. The existing deepest-first sort and `rmdir` already remove only empty folders and never the output folder itself. Add a test with a two-level path that goes stale.

**Fixed.** `_ancestor_dirs` in `src/cress/manifest.py` replaces `path_to_walk`. It returns every folder between a stale file and the output folder. `tests/test_manifest.py` covers a two-level stale path, and a parent folder that still holds a live file.
