# Changelog

## 0.4.18 — 2026-12-12

- Filter disabled and orphaned spell/item/macro actions out of the classic guide presentation.
- Keep action ordering stable and avoid rewriting unchanged secure button attributes, textures and visibility.
- Match macros to their active step and prevent unmatched actions from restoring the old floating item window.
- Avoid bag scans when no usable item actions are requested, use known slots for cooldown lookup, and retain unchanged cooldown animations.
- Respect item-window visibility settings for inline actions. Gameplay smoothness requires in-game confirmation.

## 0.4.17 — 2026-12-12

- Align Settings, bags and quest checks as matching icon buttons beside a wider view toggle. Tooltips preserve each action label.
- Give flight, boat and other guide timers a reserved strip above the footer, moving targets and step content above it.
- Stack timers with flat anchors, release their space when stopped, and keep footer controls visible during travel.

## 0.4.16 — 2026-12-12

- Make the route engine step primary again; earlier concurrent tasks no longer replace the route counter.
- Default to a compact Active tasks view: Do now first, followed by unfinished Along the way tasks.
- Replace My step with an All steps / Active tasks toggle and remember a separate height for each view.
- Label upcoming instructions in the overview, preserve manual completion and keep engine routing unchanged.
- Reuse the existing flat row pool; excluded rows take no space and do not intercept clicks.
- Hide the empty target section and remove the extra blank viewport beneath short active-task lists.

## 0.4.15 — 2026-12-10

- Show only unprotected quest items with an associated quest the game confirms was handed in.
- Exclude unverified items, disposal-only marks and items for known ongoing uses from the review list.
- Recheck confirmed hand-in status at deletion and explain the filtered empty state.

## 0.4.14 — 2026-12-10

- Protect quest items whose tooltips match quests still in the quest log, including completed quests awaiting hand-in.
- Disable deletion for unverified items rather than offering Delete when no reliable quest link is available.
- Show Keep on protected rows and clarify that completed objectives are not the same as a turned-in quest.

## 0.4.13 — 2026-12-10

- Add a small backpack button beside Settings to open quest-item bag review.
- Reserve space between Settings and My step for the icon at all supported window widths.

## 0.4.12 — 2026-12-10

- Add a quest-item bag review window via /phyz bags and Quest Cleanup settings.
- Show completed associated quests, disposal marks, uncertain items and protected active-quest/current-guide items with reasons. This is a review list, not proof that an item has no future use.
- Require individual confirmation for an entire stack and recheck item identity, stack count, lock state and known needs before deletion. No automatic or bulk deletion.

## 0.4.11 — 2026-12-01

- Exclude hidden background steps and hidden rendered rows from My step navigation and the current-step counter.
- Preserve navigation to visible unfinished concurrent tasks and skip hidden rows when advancing past completions.

## 0.4.10 — 2026-12-01

- My step now skips completed runs when the engine counter still points at a manually completed step.
- Keep earlier unfinished concurrent tasks selectable and honor Mark as not complete when choosing the current step.

## 0.4.9 — 2026-11-27

- Replace the close X with a minus button that minimizes the guide to a small restore bar, without disabling the addon.
- Reduce footer button labels to 10-point text for additional clearance.
- Replace the crossed map portrait with a quest-scroll icon.

## 0.4.8 — 2026-11-26

- Add Mark as complete and Mark as not complete to the step context menu.
- Remember manual completions per character and guide; exclude completed sticky tasks from active navigation.
- Reopening clears the manual mark and reactivates the task; normal automatic objective checks still apply.

## 0.4.7 — 2026-11-20

- Keep the native innkeeper confirmation dialog available instead of hiding it and clearing the pending interaction. Accept the dialog to bind your Hearthstone.
- Recognize successful manual bindings even with bind automation disabled or Shift held.
- Clarify the bind automation setting: it selects the home option; the player confirms the bind.

## 0.4.6 — 2026-11-18

- My step, the current-step highlight and header counter now prefer the earliest unfinished active task, including sticky steps before the main sequence counter.
- Preserve engine progress and exclude completed or skipped active tasks from this selection.

## 0.4.5 — 2026-11-18

- Align My step using the current calculated row offset rather than stale native screen coordinates after a guide refresh.
- Remove coordinate-based scroll retries; preserve guide progress and the flat row layout.

## 0.4.4 — 2026-11-17

- Avoid reanchoring unchanged guide rows and item buttons during routine refreshes.
- Refresh row text and styling only when their displayed values change.
- Stop unchanged item docking from requesting repeated full guide redraws.
- Disable mouse input on the transparent legacy item container so it cannot intercept world clicks.
- Gameplay smoothness and NPC interaction require confirmation in game.

## 0.4.3 — 2026-11-17

- Anchor guide-list rows directly to the scroll container instead of chaining them to every previous row.
- Reflow row offsets when wrapped text or completion changes their heights.
- Bounds native anchor dependency depth for late-step item buttons; addresses the recursive layout path seen in Error #109 reports.
- Retains current-step scrolling, hidden-row collapse and final-step scroll space. Crash resolution still requires confirmation on the affected client.

## 0.4.2 — 2026-11-17

- Removed full layout rebuilding and duplicate item docking from step-advance hooks.
- Added layout re-entry protection and coalesced resize updates to the next frame.
- Retained lightweight progress updates and native item/target refresh hooks.
- Preventive hardening after an Error #109 freeze report; the report does not identify a confirmed root cause.

## 0.4.1 — 2026-11-17

- Rewrote repository and packaged READMEs for players, covering features, installation, controls, guide availability and support.
- Moved development details out of the main introduction and clarified optional addons and licensing.

## 0.4.0 — 2026-11-17

- Replaced the hand-built frame, portrait rim and corner art with Blizzard's native window template and a basic-template fallback.
- Replaced stretched button textures with real UIPanelButtonTemplate controls while preserving their actions and tooltips.
- Unified header, progress, content and footer spacing; retained completed-step colours, inline item use and docked clickable targets.
- Removed the custom step-corner mask and unused highlight drawing, retaining native grunge and a restrained current-step tint.
- Corrected load-time event handler registration order for Forever.
- Added tests for native templates, fallback, forwarded button actions and event registration order.

## 0.3.5 — 2026-11-17

- Dock active item buttons at the right of their owning step, with text clearance.
- Preserve secure item actions, tooltips and cooldowns; clip icons to the viewport.
- Defer secure layout changes during combat; unmatched actions retain their existing container.

## 0.3.4 — 2026-11-17

- Restored visible native grunge texture in the step panels with brighter texture tints.
- Added a small chamfer mask for clipped panel corners, preserving border-free highlighting.
- Includes v0.3.3's extra right-side scrollbar clearance.

## 0.3.3 — 2026-11-17

- Added 10px of right-side clearance between guide rows and the scrollbar area.

## 0.3.2 — 2026-11-16

- Docked Active Targets in its own section above the footer, preserving secure click-to-target buttons.
- Keep current NPC buttons available after interaction for retargeting; refresh them with guide target updates.
- Show the NPC name for a single target and an empty-state message when none are available.
- Defer docking changes during combat; automatic targeting still requires a player click under the client's secure-action rules.

## 0.3.1 — 2026-11-16

- Centred the round map emblem inside a plain bronze rim, removing the offset tracking artwork.
- Replaced purple scrollbar controls with native WoW arrows and a bronze thumb.
- Restyled the navigation pointer and distance label in gold without changing routing or rotation.

## 0.3.0 — 2026-11-16

- Restyled the guide after the classic profession-window reference: one bronze frame, round map emblem, dark textured body and integrated header/footer.
- Added a green guide-progress strip below the title.
- Replaced footer icons with red-and-gold Settings, My step and Check quests buttons.
- Matched Active Targets to the same bronze and dark-panel styling.
- Preserved guide behaviour, location captions, completed-step colours and border-free current-step highlighting.

## 0.2.12 — 2026-11-15

- Removed the active-step border; retained the background highlight and all other styling.

## 0.2.11 — 2026-11-15

- Replaced the active-step border artwork with a simple one-pixel yellow outline.

## 0.2.10 — 2026-11-15

- Added small zone and coordinate captions from each step's guide waypoint when available.
- Restored softer rounded border artwork while retaining scroll clipping.
- Matched row width to the viewport so both sides of the highlight have equal clearance.

## 0.2.9 — 2026-11-15

- Inset the active-step border and clip child highlights to the guide viewport.

## 0.2.8 — 2026-11-15

- Completed steps use grey text and a darker background, including embedded text colours.
- Current step has a yellow border glow and warm highlight; future steps keep their existing appearance.
- Added a Go to current step footer button to align the active step at the top of the guide viewport.

## 0.2.7 — 2026-11-15

- Added a check button beside Settings to reconcile the current guide with turned-in quests.
- Saves completion per character and guide, with signatures to avoid skipping changed quest instructions.
- Advances past checked quest steps and dims them in the list; retains mixed and unfinished actions.
- Reports newly marked and total checked steps without modifying the quest log.

## 0.2.6 — 2026-11-15

- Align the current step's top edge with the guide viewport when advancing.
- Use actual row positions to avoid scrolling drift with wrapped text.
- Allow the last steps to align at the top as well.

## 0.2.5 — 2026-11-15

- Reduced the quest header icon to 20px and removed its overlapping class badge.
- Reduced the guide title font to 11 and added padding and line spacing in a taller header.

## 0.2.4 — 2026-11-15

- Added a saved “Show active-step boxes” setting under Guide Window, off by default.
- Hiding the boxes leaves the main guide list, step logic and navigation running.
- Re-enabling restores boxes immediately, including after a temporary alpha command.

## 0.2.3 — 2026-11-15

- Added prominent step headings instead of small corner numbers in the guide list.
- Improved wrapped objective padding, line spacing and active-step card spacing.
- Separated the guide header from the first row and active-step boxes.
- Raised the default font to 12, including a one-time migration for existing profiles.

## 0.2.2 — 2026-11-15

- Added optional local personal-guide companion support using the native importer.
- Personal guide payloads remain outside this repository and release ZIPs.

## 0.2.1 — 2026-11-15

- Fixed release packaging to include the Phyz theme and UI modules.
- Added GitHub publishing and installable release ZIP automation.

## 0.2.0 — 2026-11-15

- Rebuilt directly from RestedXP Guides v4.11.36.
- Retained RestedXP's guide window, step engine, map pins and waypoint navigation.
- Added a WoW Classic theme with opaque dark panels, native font and Blizzard borders.
- Added private settings and `/phyz` commands.
- Removed the earlier OpenXP modules and routes.
- Kept Shortest Path from automatically taking over Phyz navigation.

Static file-reference and installation checks passed. In-game testing is pending.
