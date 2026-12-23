# M1.1 dependency review for Windows x64

**2026-12-21 · Python verified, npm deferred by owner.** The revised inventory and separate Python installation were approved. The subsequent npm hold takes precedence. See [toolchain status](#toolchain-status) and [verified Python setup](#verified-python-setup). The [previous review](M1_DEPENDENCIES_2026-12-19.md) is retained for history only.

## Direct inventory

| Scope | Exact pins | Declared license |
|---|---|---|
| Browser | react@19.3.1, react-dom@19.3.1 | MIT |
| Build | vite@8.4.4, @vitejs/plugin-react@6.3.1 | MIT |
| CSS | tailwindcss@4.3.5, @tailwindcss/vite@4.3.5 | MIT |
| Type checking | typescript@5.9.3 | Apache-2.0 |
| Types | @types/node@22.19.11, @types/react@19.3.4, @types/react-dom@19.3.0 | MIT |
| API | fastapi==0.168.3, pydantic==2.14.4 | MIT |
| Server | uvicorn==0.58.0 | BSD-3-Clause |
| Database | SQLAlchemy==2.1.10, alembic==1.20.1 | MIT |
| Tests | pytest==9.2.0, httpx==0.29.0 | MIT, BSD-3-Clause respectively |

Inputs are [web package.json](../apps/web/package.json), [API requirements](../apps/api/requirements.in) and [test requirements](../apps/api/requirements-dev.in). SQLite comes with CPython. Keep the private npm workspace. Use the [Tailwind Vite integration](https://tailwindcss.com/docs/installation/using-vite) without direct PostCSS or its Tailwind adapter. PostCSS remains transitive. Add [shadcn/ui](https://ui.shadcn.com/docs/installation/vite) components, Lucide, routing and UI tests as screens need them after review. No scaffolding CLI, browser download, charting, AI or external connector packages here.

## Compatibility and security (initial metadata review, 2026-12-20)

- [Vite 8.4.4](https://registry.npmjs.org/vite/8.4.4) and [React plugin 6.3.1](https://registry.npmjs.org/@vitejs/plugin-react/6.3.1) require Node `^20.19.0 || >=22.12.0`. The plugin accepts Vite ^8.0.0. [Tailwind plugin 4.3.5](https://registry.npmjs.org/@tailwindcss/vite/4.3.5) accepts Vite 8. React DOM needs React ^19.3.1. Type package peers match. Checked required and present optional peers and Node engine ranges against 22.24.0. Keep the existing JS TypeScript compiler pin and run [type checking separately](https://vite.dev/guide/features.html#typescript) before bundling in M1.3. Test both Node and native bindings after installation.
- **B02.** Installed Node 22.20.0 meets the direct engines but predates [December security fixes](https://nodejs.org/en/blog/release/v22.24.0). The earlier npm 10.9.3 review found bundled tar and minimatch advisory matches. Use the [22.24.0 LTS Windows x64 ZIP](https://nodejs.org/dist/v22.24.0/node-v22.24.0-win-x64.zip) with [npm 10.9.9](https://registry.npmjs.org/npm/10.9.9) under `<local-path>` per B02. Node core MIT, npm Artistic-2.0. npm declares tar ^7.5.22 and minimatch ^9.0.9. Verify the actual bundled versions and advisories before use. The [published SHA-256](https://nodejs.org/dist/v22.24.0/SHASUMS256.txt) for that ZIP is `4263b6f719b291ceec663d4416100e745429f3981e76eb97d362409e635e3366`. Recheck the [signed list](https://nodejs.org/dist/v22.24.0/SHASUMS256.txt.asc) against a trusted Node release key and compare Get-FileHash before extracting to a fresh directory. No archive verified yet. Do not change global Node or PATH.
- **B03.** Current Python 3.13.7 predates [3.13.18 security fixes](https://www.python.org/downloads/release/python-31318/), which lack an official Windows installer. Recommend standard GIL-enabled [CPython 3.14.11 x64](https://www.python.org/downloads/release/python-31411/) as the smaller upgrade. [3.15.3](https://www.python.org/downloads/release/python-3153/) is also viable. Both have [official Windows x64 installers](https://www.python.org/downloads/windows/) and matching wheel metadata. Recheck release hashes and signatures before any approved setup. Use a separate location on D: without global registration, launcher or PATH changes. Do not replace the existing interpreter. Commands below target 3.14.11 only. Regenerate the platform lock for any different interpreter.
- **B04.** PyPI reports advisories for [pip 25.2](https://pypi.org/pypi/pip/25.2/json) bundled with current Python. No reported matches for the existing 26.2.1 or proposed [26.3.1](https://pypi.org/pypi/pip/26.3.1/json) (MIT). Bootstrap only a venv created without pip. Check the wheel hash below against PyPI again.
- The [GitHub reviewed npm advisories](https://docs.github.com/en/rest/security-advisories/global-advisories) returned no active matches for the 41 web candidates or npm 10.9.9. The [picomatch](https://github.com/advisories/GHSA-fc5q-39xc-vjpf) and [npm](https://github.com/advisories/GHSA-3966-f6p6-2qr9) results were withdrawn. PyPI JSON reported no vulnerabilities for the 27 Python candidates. These are dated metadata checks. Recheck actual locks, bundled code, advisory changes and licenses before installation. Never submit project files or an npm audit inventory.
- No preinstall/install/postinstall hooks declared in the candidate web manifests. Keep scripts disabled, including prepare/prepublish hooks in lightningcss, enhanced-resolve and csstype. Inspect all Windows binaries. Stop if a binding is missing. Other license declarations include MPL-2.0 (lightningcss, certifi), BlueOak-1.0.0, BSD, ISC, Apache and PSF. Review distribution notices before release. No telemetry SDK, exporter or auto-instrumentation. Check the transitive OpenTelemetry API offline in M1.2. Use HTTPX ASGITransport with lifespan coverage.
- At M1.3 apply [Vite server safeguards](https://vite.dev/config/server-options.html) and the [local security contract](SECURITY.md). No wildcard hosts or broad CORS. Test the API namespace separately from SPA fallback. Keep secrets out of public variables and dist.

## Candidate graph and storage

Reviewed version manifests from `https://registry.npmjs.org/<package>/<version>`, GitHub `/advisories?ecosystem=npm&type=reviewed&affects=<package@version,...>` and `https://pypi.org/pypi/<package>/<version>/json`. Selected Windows x64 candidates by ranges, including applicable optional native packages. The following 31 supplement the ten direct web pins. Actual npm hoisting and cross-platform lock entries can differ.

```text
scheduler@0.28.0 undici-types@6.21.0 csstype@3.2.4 postcss@8.5.35
rolldown@1.5.1 picomatch@4.0.7 tinyglobby@0.2.17 lightningcss@1.33.0
@rolldown/pluginutils@1.1.2 @tailwindcss/node@4.3.5 @tailwindcss/oxide@4.3.5
nanoid@3.3.20 picocolors@1.1.1 source-map-js@1.3.0 @oxc-project/types@0.163.0
@rolldown/binding-win32-x64-msvc@1.5.1 fdir@6.5.0 detect-libc@2.1.2
lightningcss-win32-x64-msvc@1.33.0 jiti@2.7.0 magic-string@1.5.1
enhanced-resolve@5.27.3 @jridgewell/remapping@2.3.5 @tailwindcss/oxide-win32-x64-msvc@4.3.5
@jridgewell/sourcemap-codec@1.6.0 tapable@2.3.6 graceful-fs@4.2.12
@jridgewell/gen-mapping@0.3.13 @jridgewell/trace-mapping@0.3.31
@jridgewell/resolve-uri@3.1.3 napi-windows-process-start-time@0.1.0
```

Checked Requires-Python, declared active dependency ranges and non-yanked Windows x64 compatible wheels for 3.13.7, 3.14.11 and 3.15.3 using simulated CPython tags and environment markers. All 27 candidates matched, plus pip. These 20 supplement the seven direct Python pins.

<!-- python-transitive -->
```text
anyio 4.16.0, certifi 2026.11.20, httpcore 1.0.9, idna 3.22
colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0
starlette 1.11.2, typing-extensions 4.16.0, typing-inspection 0.4.5
annotated-doc 0.0.7, opentelemetry-api 1.46.2, click 8.5.1, h11 0.16.0
annotated-types 0.8.0, pydantic-core 2.50.5, Mako 1.4.3, MarkupSafe 3.0.4
```

| Component | Metadata result | Planning allowance |
|---|---|---|
| Web | 85,584,070 bytes unpacked (~81.6 MiB), previously 399,000,378 bytes | 120–250 MiB |
| Python 3.14 | 10,538,771 bytes compressed wheels including pip | 60–120 MiB with venv |
| Cache and temporary files | Unmeasured | 0.5–1 GiB |

Reserve about 2 GiB on D: for setup excluding toolchains, builds and a separate reproduction copy. Retain the 5 GB project allowance and measure actual deltas later. No runtime RAM or performance claims.

## Toolchain status

The official Windows ZIPs matched their SHA-256 values. Windows Authenticode returned Valid for node.exe (OpenJS Foundation) and python.exe (Python Software Foundation). Node's signed list was verified with gpgv and the [Node release keyring](https://github.com/nodejs/release-keys) using the [published fingerprint](https://github.com/nodejs/node/blob/v22.24.0/README.md) `5BE8A3F6C8A5C01D106C0AD820B1A390B168D356`. The standard [Python ZIP](https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.zip) matched the [Windows index](https://www.python.org/ftp/python/index-windows.json) SHA-256 `3cc72b5a42e613a1927f9fcf8c595760164fb488ec86db37bda4d6c6f0e75d6e`. Both are separate extractions on D: with no global registration or PATH change.

The runtime archive includes npm 10.9.9. Its bundled [tar 7.5.22](https://github.com/advisories/GHSA-3wwj-8j6r-q339), [glob 10.5.0](https://github.com/advisories/GHSA-3g3m-2fjr-6pw4) and [minimatch 9.0.9](https://github.com/advisories/GHSA-c859-jr93-m5j4) matched active advisories. A query for npm itself misses these component findings. The matches concern installer components. No OpenReach web lock or web installation was attempted. Before resuming, review a supported npm bundle with corrected components, verify actual versions and recheck active advisories. Do not patch bundled files in place.

## Verified Python setup

The [Windows x64 Python 3.14 lock](../apps/api/requirements-win-py314.lock) covers seven direct and twenty transitive packages. The lock excludes bootstrap pip. Each wheel was checked against the resolver report and PyPI release digest, version, wheel tag, dependency ranges, license and vulnerability metadata. All 27 matched the inventory. No active PyPI vulnerability entries were returned for these versions. Revalidate metadata before refreshing the lock.

For a fresh local reproduction with the verified, ignored wheel cache, use the following PowerShell commands at the repository root. They require the verified runtime and existing project venv. Stop if the destination exists. The bootstrap file contains `pip==26.3.1 --hash=sha256:5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb`. Set TEMP and TMP only in the current session. Recheck memory and disk before installs.

```powershell
$ErrorActionPreference = 'Stop'
$env:TEMP = (Resolve-Path .cache/tmp).Path
$env:TMP = $env:TEMP
$env:PIP_CONFIG_FILE = 'nul'
$py = $env:OPENREACH_PYTHON
$fresh = '.cache/repro314'
if (Test-Path -LiteralPath $fresh) { throw 'Choose a fresh project-local reproduction directory' }
$other = Join-Path $fresh 'Scripts/python.exe'
$flags = @('--no-index','--find-links=.cache/wheels','--only-binary=:all:','--require-hashes')
$pip = @('-I','-B','-m','pip','--isolated','--disable-pip-version-check','--cache-dir=.cache/pip')
& $py -I -B -m venv --without-pip $fresh
if ($LASTEXITCODE) { throw 'venv failed' }
& .\.venv\Scripts\python.exe @pip --python $other install @flags -r .cache/pip-bootstrap.txt
if ($LASTEXITCODE) { throw 'pip bootstrap failed' }
& $other @pip install @flags -r apps/api/requirements-win-py314.lock
if ($LASTEXITCODE) { throw 'wheel installation failed' }
& $other @pip check
if ($LASTEXITCODE) { throw 'dependency check failed' }
& $other -I -B -m unittest discover -s tests -v
if ($LASTEXITCODE) { throw 'workspace tests failed' }
```
