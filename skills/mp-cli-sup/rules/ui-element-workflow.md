# ui-element-workflow — uid and element-screenshot protocol

Read this when repairing Mini Program UI, interacting with a specific element, cropping a single
element, or debugging layout through runtime evidence.

## Principle

Read `query --all` in a persistent session. Match one target by selector, route,
text and position. Never infer its uid from order or reuse a sample value.
`query` appends. `snapshot` renumbers the map. After snapshot, reconnect, navigation
or node replacement, re-query before acting. If identity is uncertain, stop.
Use `tap` or `input` with the returned uid. Long presses, `elementTrigger` and
`elementScreenshot` require `step`. Replace `<returned-uid>` in JSON with that
exact value. Never send placeholders.

Also: `tap`/`input`/`step` actions resolve when DevTools
DISPATCHES the event, NOT when the page's async handler (`wx.request`→`setData`) finishes — settle
with `vince-mp step '{"type":"wait","ms":300}'` (or wait on the expected post-state) before
re-reading `data` to assert the effect; re-poll once if it still looks unchanged. (Without a session — `--no-session` / a one-shot `run` — a uid
lives only inside that single process, the old model.)

## Workflow

```bash
vince-mp session start
vince-mp data                                   # read route/pageData when state is unknown
vince-mp query .target --all --position
```

Read the result before the next call. For a tap, pass the selected uid as
the argument to `vince-mp tap`. Wait for the expected effect and verify
`vince-mp data`. For a screenshot, use the same lookup in the live session
and send this JSON to `vince-mp step` after substitution.

```json
{"type":"elementScreenshot","uid":"<returned-uid>","output":"captures/target.png","padding":4}
```

Use an existing parent directory under `--workspace-root` for `output` (here `captures/`).
`elementScreenshot` needs a fresh
uid, then takes a full screenshot and crops by `offset()`/`size()`. On Skyline pages where
enumeration or geometry hangs, report the bounded error instead of guessing a rectangle.

## Skyline blockers

If `query`/`snapshot` returns `SNAPSHOT_ELEMENT_ENUMERATION_TIMEOUT`, `QUERY_TIMEOUT`, or geometry
errors, treat uid actions and `elementScreenshot` as blocked for that page state — continue with
route/pageData/full-screenshot evidence instead of guessing coordinates. `elementScreenshot`
failing with `ELEMENT_GEOMETRY_UNAVAILABLE` or `ELEMENT_SCREENSHOT_BOUNDS_INVALID` is reported from
the CLI JSON, not worked around.

Prefer a **concrete selector** (`view`, `.item`) over the universal `*` for `snapshot`; `*` is not
supported by every renderer and yields `SNAPSHOT_ELEMENT_ENUMERATION_FAILED`.

## Anti-patterns

- Do not guess a rectangle and crop manually when no uid geometry exists.
- Do not reuse a uid after navigation/mutation without re-querying (the CLI flags it, e.g. `STALE_OR_UNKNOWN_UID`).
- Do not write captures outside `--workspace-root`.
- Do not auto-launch/relaunch DevTools to get a screenshot unless the user allowed that side effect.

## Verification

After applying this file: (1) a `query`/`snapshot` preceded each uid action (in the same session, or
the same one-shot `run`); (2) `elementScreenshot` had an explicit `output` under `--workspace-root`;
(3) Skyline timeouts were reported as blockers with pageData/full-screenshot evidence preserved.
