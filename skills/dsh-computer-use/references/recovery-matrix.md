# Recovery matrix (L3) — read only when a CUA call fails

Contract pointer (in SKILL.md S4): this file is read only on the failure path. Each row has four
parts: the observable signal, the next concrete call with its parameter choice, a numeric attempt
cap, and how to hand back. The body owns the cross-signal caps (2 attempts per class, three
consecutive loops = hand back); rows here never exceed them.

Priority when two rows match: SESSION_LOCKED stops everything; STALE_SNAPSHOT and WINDOW_CHANGED
usually resolve on attempt 1 of their own class; everything else in table order. No row ever repeats
an identical call; the Cap column is the row's own limit, and at cap the next step is the hand-back.

| Signal (observable) | Next concrete call (parameter choice) | Cap | Hand back |
| --- | --- | --- | --- |
| AX tree empty or unusable (no nodes, or one generic node) | attempt 1: getAccessibilityTree on the same window changing exactly one parameter from the S1 first read — details false→true, keep maxElements 200 and maxDepth 8 (raising maxElements cannot add nodes to a 0-1-node tree, so the changed parameter must be the one that can change the result); attempt 2: window.getScreenshot() and answer or act from the image | 2 | hand back with the window title, the node count seen, the screenshot path, and the question the user must answer |
| STALE_SNAPSHOT | attempt 1: getAccessibilityTree({maxElements: 200, maxDepth: 8}) on the same window, then re-resolve the element id from that new output before acting | 1 | hand back with the id that was used and the program it came from, so the stale snapshot is auditable |
| WINDOW_CHANGED | attempt 1: app.getWindows() to re-list, re-select by title and bounds, then one bounded getAccessibilityTree on the chosen window | 1 | hand back with the old and the new window titles and bounds, plus what the task had already changed |
| FOREGROUND_REQUIRED | attempt 1: say in one line why the foreground is needed, then app.activate() and a fresh getAccessibilityTree read on the same window | 1 | hand back if the same code returns: the app cannot take focus and the user must bring it forward; a second identical activate is not a retry |
| SCREENSHOT_REQUIRED | attempt 1: one fresh same-window getScreenshot() and derive relative coordinates from it inside the same program. getScreenshot takes no parameters, so there is no parameter to vary and a second identical capture is not a retry | 1 | hand back with the screenshot path and the coordinate source if the capture does not resolve the action |
| SESSION_LOCKED or sessionLocked true | no call — stop UI work and stop sending input, then ask the user to unlock the desktop session | 0 | hand back the session state and the unlock request; no detour, no other channel, no bypass |
| App absent from listApps, or getApp returns APP_UNAVAILABLE | attempt 1: cua.listApps() and resolve by id/bundle id (displayName is localized); attempt 2: cua.findApps() with an English name and verify the returned id before cua.getApp() — a Chinese query can return [] or a different app | 2 | hand back with the identifier searched, the ids returned, and which one (if any) matches the app the user named |
| APP_APPROVAL_UNAVAILABLE | no call — do not retry and do not substitute another app; this session cannot resolve apps through getApp | 0 | hand back with the exact error string and ask the user to approve that app in DSH Settings → Computer Use, or rerun in the main session (added 2026-11-29 from Reality finding R-01) |
| Window not on the current Space (onCurrentSpace false), or onCurrentSpace null (unknown Space membership) | no call for false — app.show() does not switch Spaces and is not recovery here; for null: one app.getWindows() re-read, still null → hand back, never click blind | 0 | hand back asking the user to move the window to the current Space or select the Space it is on; for null hand back the unknown Space state; never activate as a way to switch Spaces |
| Stage Manager reduced geometry or off-screen bounds | attempt 1: app.show(), then app.getWindows() again and recompute from the reported bounds, with a fresh same-window screenshot before any coordinate | 1 | hand back with the bounds seen and the request to exit Stage Manager for this window |

A truncated non-empty tree is not fresh actionable evidence. If the current host
supports a bounded subtree read, select the task-relevant subtree from a verified
window and do one narrower read. If still truncated or there is no subtree API,
hand back rather than expanding the scan or acting on unseen elements.

Never use a recovery row to work around a permission or authentication stop.
Report only task-relevant, nonsecret window details. Do not transmit screenshot
files or raw UI trees without explicit approval.

A signal that matches no row is handed back raw: the body may not promise it a recovery, and no row
may be improvised mid-task.
