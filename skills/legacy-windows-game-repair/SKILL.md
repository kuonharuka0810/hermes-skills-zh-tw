---
name: legacy-windows-game-repair
description: "Use when repairing old Windows CD-ROM games on Windows 11."
version: 1.0.0
author: kuonharuka0810
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [retro-games, windows, directdraw, cdrom]
---

# Legacy Windows CD-ROM game repair

## When to Use

Use for copied or broken Windows 9x/XP CD-ROM installs that fail to launch on modern Windows, especially when the original media is MDF/MDS and DirectDraw is involved.

Only work on games you own, from your own media. This skill does not cover bypassing copy protection.

## Workflow

1. Reproduce launch from the game's working directory; capture native modal text and confirm process state. Back up the **entire existing install including saves** before using an old installer. Do not guess a missing registry key or patch the binary.
2. Inspect the game's imports, PE strings and registry calls when an install error is ambiguous. An original installer mounted from authentic media restores the correct 32-bit HKLM entries; verify the exact key/value and the game's expectation after installation.
3. For Alcohol 120% MDF/MDS media, detect the sector layout before converting. A Mode 1 image may have 2448-byte sectors (2352 raw + 96 subchannel); only if **every** sector has sync `00 FF*10 00` and mode byte `01`, extract bytes `[16:2064]` from each sector into an ISO. Check the ISO9660 primary volume descriptor at sector 16, its label, and volume-space count. Do **not** use this conversion for audio, mixed-mode, multisession, protected, or otherwise different layouts; retain the untouched source image. Windows can mount the resulting ISO without a third-party CD driver.
4. Install from the mounted volume instead of copying files alone. Old InstallShield setup may elevate and spawn a `_INS*._MP` child. A desktop-automation tool running at Medium integrity cannot send input to the elevated wizard (UIPI). If installer UI automation is needed, use a narrow, temporary elevated helper that discovers the exact visible dialog and acts on a reviewed control; verify each page. Avoid unattended clicks on licenses, permission/security prompts or unrelated bundled installers.
5. Distinguish CD failures from graphics failures. For DirectDraw `SetDisplayMode` errors on modern GPUs, record the exact message and disassemble or log the failing call before changing settings. Test one variable at a time. A game's `*.cfg` may select 8 vs 16 bpp; verify its format before changing it and preserve the old value. A trusted x86 `ddraw.dll` wrapper such as the official cnc-ddraw release can support palettized/legacy surfaces; copy it beside the game EXE with its default config, verify architecture/hash, and launch again. Do not stack wrappers. DDrawCompat can fix `SetDisplayMode` yet fail a later `GetAttachedSurface` for a particular game, so verify actual gameplay rather than treating a new error as success.
6. Mounted Windows ISOs may need remounting after reboot. Provide an explicit launcher that mounts the stored ISO, checks the CD volume label and registry drive letter, then starts the game with the correct working directory; test the launcher. Avoid silently adding autostart tasks. Verify save-file hashes against the backup, loaded gameplay graphics, and a responsive process before reporting success.
7. For cnc-ddraw windowed scaling, set `[ddraw]` `width`/`height` to the requested **output/client** dimensions and `windowed=true` while leaving `fullscreen=false`; the engine may still draw at its original resolution. Set `savesettings=0` if the requested startup geometry must not be overwritten on exit. Verify the client size with Win32 `GetClientRect` and capture actual displayed pixels using `PIL.ImageGrab.grab(bbox=...)` scoped to the client. App/window capture can return an entirely black `PrintWindow` image for windowed DirectDraw even while the on-screen display renders correctly; do not diagnose a black-screen failure solely from that capture. A desktop crop can also retain a *stale* title frame when the old DirectDraw window is not foreground; do not use an unchanged loading percentage alone to infer a hang or failed click. Check process resource growth and/or a genuinely fresh visual state before interpreting a background action.
8. If the game exits around a menu transition, inspect Windows Application Event ID 1000 and `%LOCALAPPDATA%\CrashDumps\<game>.*.dmp` before changing compatibility settings. Parse x86 WER dumps with Python `minidump`'s exception stream and its `WOW64_CONTEXT` at `ThreadContext.Rva`, then disassemble the exact faulting RVA in the game EXE with `pefile`/`capstone` to separate native sprite/decode faults from DirectDraw-module faults. Sending `WM_CLOSE` during diagnostics can itself cause a crash dump at a different address; never conflate exit-induced dumps with the crash being investigated. For live full x86 dumps, Microsoft's signed Sysinternals `procdump.exe -accepteula -ma <pid> <path>` works; `procdump64.exe` emits AMD64 thread contexts. Limit large dumps to temporary scratch and remove them once analysis is complete. Test one renderer setting at a time and require post-menu gameplay/stability verification before calling the repair complete.
