# Changelog

All notable changes to cress are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.7.0] - 2026-12-06

### Added

- A new feature flag, `features.smart_typography`, off by default. When it is on, cress changes straight quotes to curly quotes, `---` to an em dash, `--` to an en dash and `...` to an ellipsis in the text of each post. Code spans, code blocks, raw HTML, URLs and shortcodes keep their characters. Heading anchors do not change: cress builds them from the text before the change. The new module `cress.typography` holds the rules.
- A new template filter, `smart_typography`, for text from front matter, such as titles and summaries. It changes text only while the feature is on, and a plugin filter with the same name replaces it. The default templates now use it on post titles and summaries.

## [0.6.0] - 2026-12-06

### Added

- A new optional config key, `watch:`, lists extra paths for `cress serve` to watch. cress resolves each path against the target repo, the same way as `template_dir`. Use it for folders that a site plugin reads outside `vault_subfolder`, such as `vault/pages`. Before, an edit to such a file started no rebuild and no live reload. `serve` skips a path that is not a folder.

## [0.5.2] - 2026-12-06

### Fixed

- `cress serve` no longer rebuilds in an endless loop on a site with a local plugin. Each build loaded `.cress/plugins/*.py` and wrote a new `.pyc` into `.cress/plugins/__pycache__/`. The watcher saw that file as a change and started the next build, about every 4 seconds, and `--live-reload` refreshed the browser each time. Two changes fix it:
  - Local plugins now load with `sys.dont_write_bytecode` set, so a build writes no `.pyc` under `.cress/plugins/`.
  - The watcher now ignores `__pycache__/`, `*.pyc` and `*.pyo` paths, read-only file access (`opened` and `closed_no_write` events, which Linux reports when a build reads a file), and directory `modified` events.

  The workaround `PYTHONDONTWRITEBYTECODE=1` is no longer necessary.

## [0.5.1] - 2026-12-06

### Changed

- cress now needs `mistune>=3.3.0,<4`, and the lock file holds mistune 3.4.0. Block quotes and callouts now pass mistune's lazy continuation lines to the quote body. So `> foo` followed by an unquoted `===` line stays one paragraph, as CommonMark requires, and does not become a heading.

### Fixed

- `cress build` no longer fails with `ValueError: too many values to unpack` on a post with a block quote or a callout. The range `mistune>=3.2.0` let an install without the lock file, such as `uv tool install`, take mistune 3.3 or later, which returns three values from `extract_block_quote`.
- A URL fragment no longer becomes an inline tag. Before, `[the manual](https://example.com/manual/#import)` gave the post the tag `import`. The tag scan now skips Markdown link targets, reference definitions, autolinks, bare URLs and wikilinks, so `[[#Heading]]` does not make a tag either.
- A rebuild now removes every empty folder above a stale file, not only its direct parent. Before, a build with `--no-drafts` after a build with drafts left an empty `_drafts/` folder in the output.

## [0.5.0] - 2026-11-16

### Added

- `index.extra` config list: frontmatter field names that `cress index` adds to every record, under a new `extra` map. Every listed name is a key, with `null` when the post does not set the field. Dates become ISO 8601 strings, and lists and maps pass through at any depth. A value that JSON cannot carry becomes `null` with an `unsupported_extra_value` warning in `cress index`, and `cress validate` fails on it. Only `index` and `validate` use the list; templates do not see the fields. The envelope stays at `version: 1`, so a consumer detects the feature from the `extra` key.

### Fixed

- `cress validate` now reports broken wikilinks as `broken_wikilink` issues and fails on them. Before, the check never ran: it discarded its warnings, and it matched the whole post body as one link target instead of the rendered links. It now renders each body as `cress build` does, so a `[[link]]` inside code is not checked, and a link to a post that has no `slug:` yet resolves to its promised slug. A vault with a broken wikilink that passed `validate` before now fails it.

## [0.4.0] - 2026-09-27

### Added

- `og_image` post frontmatter field: a separate social-share card. It is
  resolved through the attachment pipeline exactly like `image` (hashed,
  staged, absolutized) and wins for the `og:image` tag only — the page hero
  stays `image`. A missing file emits a `missing_og_image` warning.
- `site.name` config field: the value of the new `og:site_name` meta tag,
  which the shipped `_meta.html` now emits on every page. It defaults to
  `site.title`, so single-site products configure nothing. Set it when one
  product ships several cress sites, so each attributes to the product rather
  than to its own title.

### Fixed

- `twitter:card` is no longer gated on `site.twitter_handle`. Sites configured
  without a handle now emit `<meta name="twitter:card" content="summary_large_image">`
  where they previously emitted no card declaration at all, so their X unfurls
  change from a small square thumbnail to a large card. `twitter:site` stays
  gated on the handle.

## [0.3.0] - 2026-08-18

### Added

- `cress index` subcommand: emits the vault's post list as structured data
  without building the site — no vite-manifest dependency, no disk writes, so
  a host app can run it before or during its own build. Human listing by
  default (`<date>  <path>  <title>`); `--json` puts one record per post at
  `result.posts` in the standard envelope (title, slug, prefix-relative
  `path`, absolute `url`, dates, summary, author, tags, categories, reading
  time, draft flag, content-hashed hero-image URL). Slugless posts get the
  same slug `cress build` will write back later; `--drafts` opts drafts in
  with their unlisted preview paths.
- Public `cress.pages.post_path` / `post_url` helpers (previously private) for
  code that needs a post's site-root-relative or prefix-applied URL.

## [0.2.0] - 2026-08-12

### Added

- `--list-drafts` option for `cress serve`: includes drafts in the article
  index with links to their previews.
- Obsidian-style callout boxes (`> [!note] Title`), with the usual Obsidian
  type aliases mapped onto the info / success / warning / error styles.
- `paginate: 0` disables pagination: every post on a single index, tag, or
  category page.
- Static-pages mode (`static_pages: true`) for evergreen documentation sites:
  folder-hierarchy URLs, optional dates, per-folder slug uniqueness, and a
  sidebar/breadcrumb navigation tree derived from each page's `url_path`.
- Stylesheet wiring via a build tool's Vite manifest (`vite_manifest`,
  `vite_asset_prefix`, `extra_stylesheets`).

### Changed

- `vault_subfolder` is now optional; omit it to publish the whole vault.
- `cress serve --live-reload` now watches the template directory as well, so
  template edits trigger a rebuild.

## [0.1.0] - 2026-06-15

### Added

- Initial public release.
- Render an Obsidian vault to static HTML: frontmatter parsing, draft
  partitioning, slug planning with write-back, wikilinks, embeds, inline tags,
  shortcodes, heading anchors, and Pygments syntax highlighting.
- `build`, `validate`, `serve` (with `--live-reload`), and `publish` commands,
  each with a `--json` machine-readable envelope.
- RSS/Atom feeds and sitemap generation.
- Plugin API with six decorators (`shortcode`, `inline`, `template_filter`,
  `template_global`, `hook`, `page`).
- Manifest-tracked output writer so only cress-owned files are cleaned up.

[Unreleased]: https://github.com/chalkstreamdev/cress/compare/v0.6.0...HEAD
[0.6.0]: https://github.com/chalkstreamdev/cress/compare/v0.5.2...v0.6.0
[0.5.2]: https://github.com/chalkstreamdev/cress/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/chalkstreamdev/cress/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/chalkstreamdev/cress/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/chalkstreamdev/cress/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/chalkstreamdev/cress/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/chalkstreamdev/cress/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/chalkstreamdev/cress/releases/tag/v0.1.0
