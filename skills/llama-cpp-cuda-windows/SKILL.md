---
name: llama-cpp-cuda-windows
description: "Use when building llama.cpp with CUDA on Windows."
version: 1.0.0
author: kuonharuka0810
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [llama.cpp, cuda, windows, build]
---

# Build llama.cpp with CUDA on Windows

Use when building llama.cpp with CUDA on Windows (Git Bash / MSYS2 host).

## Steps
1. Install toolchain (not-admin friendly):
   - `winget install Kitware.CMake --scope user --silent`
   - `winget install Microsoft.VisualStudio.2022.BuildTools --override "--quiet --wait --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"`
   - `winget install Nvidia.CUDA --silent` (needs CUDA >= 12.8 for Blackwell sm_120, e.g. RTX 5070/5070 Ti)
2. Build from a `.cmd` wrapper (MSVC needs vcvars64): call vcvars64.bat, set CUDA_PATH, then `cmake -B build -DGGML_CUDA=ON` + `cmake --build build --config Release`. Run in background with `> build.log 2>&1` — CUDA kernel compile alone takes 10-25 min on 8 cores.

## Pitfalls
- **MSYS mangles `cmd /c`**: in Git Bash always `MSYS_NO_PATHCONV=1 cmd /c script.bat`; plain `cmd //c` exits instantly. `&&` inside `cmd /c` from MSYS is unreliable — prefer a batch file.
- **winget CUDA is minimal**: runtime DLLs (cublas64_13.dll, cudart64.dll) are NOT on PATH and NOT in `bin/` — they live in `CUDA\v13.x\bin\x64\`. Exes crash with 0xC0000135 (missing DLL) at startup otherwise. Add `bin\x64` to the user PATH in System Properties > Environment Variables, then open a new terminal. `bin/` itself has nvcc etc. but no CUDA runtime DLLs.
- **Missing UCRT on bare systems**: if `api-ms-win-crt-*.dll` are absent from System32 (only in System32\downlevel), 64-bit MSVC exes and even vc_redist.x64.exe fail to start. ldd from MSYS does not surface this; the reliable fix is winget `Microsoft.VCRedist.2015+.x64` or copying DLLs next to the exe.
- **Build exit 0 is not runnable**: verify with `llama-cli.exe --version`, `--list-devices` (should show CUDA0 + GPU), and a real run (e.g. `llama-embedding.exe` with a small model) — capture output via batch file, not MSYS redirection (MSYS can swallow native stdout).
- **Checkout is not necessarily the running binary**: compare `git rev-parse HEAD` with the actual `llama-server.exe --version`; version may name an entirely different fork after its ZIP replaced `build/bin/Release`. If a matching ZIP exists, compare SHA-256 of the EXE and key DLLs inside it with installed files before attributing behavior to the source checkout. Inspect the launcher's exact executable path and flags, not just the repository remote.

## Verification signals
- `system_info` line in any run shows `CUDA : ARCHS = 1200 | USE_GRAPHS = 1` on Blackwell.
- `--list-devices` returns `CUDA0: <GPU name> (N MiB, M MiB free)`.
