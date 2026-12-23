# Hardware and zero-cost development constraints

## Resource readiness (C02, 2026-12-20)

Aim for about 3 GiB available RAM. Lightweight sequential operations may proceed below this target when available memory and system commit are stable. Use one test worker. Recheck RAM, committed bytes and limit, and free space on C: and D: before dependency resolution, installation, builds and other expensive operations. Compare repeated samples of paging activity and rundll32 counts with responsiveness. Suspend intensive work if pressure becomes severe, paging persists or the system becomes unstable. Report abnormal process growth. Do not automatically stop processes, clean disks or adjust Windows settings or the pagefile.

Run type checking and Vite builds sequentially. For backend work use just FastAPI when practical. Local production uses compiled assets served by FastAPI with no persistent Node frontend process. Measure resource use before claiming savings. Keep temporary directories, caches and the isolated venv on D: without modifying global settings.

## Development defaults
Native Windows CMD/PowerShell, existing npm and Python venv/pip; verify Python 3.13 wheels and framework compatibility before pinning. Avoid global installs and duplicate environments. Do not install Docker Desktop, WSL, full CUDA toolkit, vector DB, ML frameworks, Redis or additional models for MVP. Avoid multiple dev servers and parallel test workers. Keep browser tabs limited; stop AI before heavy builds; never disable pagefile or delete system files. Aim for 25 GB free on C: if practical using Windows storage cleanup; no automatic cleanup. Main files on D: but Windows temp, VS Code, npm and installer caches can still use C:.

## Storage plan (estimates, not quotas)
Project source/venv/node_modules/builds 5 GB; Ollama runtime/models 7 GB; tests/caches 4 GB; data/logs 1 GB; headroom 3 GB = 20 GB planning allocation. Recheck free space before install. Paths <local-path> (ignored), <local-path>, <local-path>, optional <local-path> and <local-path> Configure cache paths per-session or explicitly approved, not hardcoded in portable app. Bound logs and retention. No model binaries committed.

## Lite profile (default)
One AI slot/loaded model; qwen2.5:1.5b (~986 MB download), context 2048, output capped, keep_alive 2m. Try 3B only after benchmarks and approval; no 7B initially. 2 network requests concurrently max, 100 items/source/run, 500 ingested/day, 50 AI analyses/day, 10 drafts/day initial defaults (user-configurable and subject to source policies, not performance promises). Keyword-first filtering, lazy UI, page size 25, SQL indexes, no embedding model at startup. Suspend jobs during pressure; handle OOM and disk errors gracefully. Rule-only operation must remain usable. Local scheduler stops when machine sleeps/shuts down; no 24/7 claim.

## Verify and benchmark
Read-only CMD checks: `git --version`, `node --version`, `npm --version`, `python --version`, `python -m pip --version`, `nvidia-smi`, `ollama --version`, `ollama list`, `where ollama`, `echo %OLLAMA_MODELS%`. If installed/running, `curl.exe http://127.0.0.1:11434/api/tags`; no pull until approved. After inference `ollama ps` checks GPU vs CPU offload. Official Windows docs https://github.com/ollama/ollama/blob/main/docs/windows.mdx ; GPU https://docs.ollama.com/gpu ; FAQ https://docs.ollama.com/faq .
Benchmark 10k synthetic records, 100 classification samples, one reply, one frontend build, end-to-end test. Measure peak working set/system commit, VRAM, free C/D disk, p50/p95 latency, error rate and UI responsiveness. Targets: no OOM/system freeze, dashboard local load ~2s after warmup, no blocked UI during AI jobs, 10k paginated records. Adjust caps based on actual results, not invented RAM allocations. Balanced and Performance profiles only after Lite succeeds.
