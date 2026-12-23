> **Historical only.** C01 superseded this proposal. Do not execute these commands. Use the [current review](M1_DEPENDENCIES.md).

# M1.1 dependency review for Windows x64

Reviewed 2026-12-19. **Proposal only.** Owner approval and a fresh resource check are pending. No package or runtime was installed. There are no resolved lockfiles yet. The machine had 391–722 MiB available RAM and as little as 6.80 GiB free on C: during preparation. Defer installs and builds while memory pressure persists.

## Proposed direct dependencies

| Scope | Exact versions | Purpose | Declared license |
|---|---|---|---|
| Web runtime | next 16.5.3, react 19.3.1, react-dom 19.3.1 | Framework and rendering | MIT |
| Web build | typescript 5.9.3 | Type checks with the established JS compiler | Apache-2.0 |
| Web types | @types/node 22.19.11, @types/react 19.3.4, @types/react-dom 19.3.0 | Match Node 22 and React 19 | MIT |
| Web CSS build | tailwindcss 4.3.5, @tailwindcss/postcss 4.3.5, postcss 8.5.35 | Planned Tailwind integration | MIT |
| API | fastapi 0.168.3, pydantic 2.14.4 | Routing and validation | MIT |
| Server | uvicorn 0.58.0 | Plain ASGI server without standard extras | BSD-3-Clause |
| Storage | SQLAlchemy 2.1.10, alembic 1.20.1 | Synchronous SQLite access and migrations | MIT |
| API tests | pytest 9.2.0, httpx 0.29.0 | Sequential tests and in-process ASGI requests | MIT, BSD-3-Clause respectively |

Inputs are [apps/web/package.json](../apps/web/package.json), [requirements.in](../apps/api/requirements.in) and [requirements-dev.in](../apps/api/requirements-dev.in). Root npm workspace is private. SQLite comes from Python. The minimum runtime is three web and five API packages plus their transitive dependencies. No separate dotenv loader, ORM driver, AI provider, component library or browser download. Review Vitest, UI testing tools, linters and any browser installation separately before they are needed. Use [HTTPX ASGITransport](https://fastapi.tiangolo.com/advanced/async-tests/) with explicit lifespan coverage. [Starlette TestClient](https://starlette.dev/testclient/) now documents httpx2, which is outside this proposal.

## Compatibility and security findings

- Node 22.20.0 satisfies [Next 16.5.3](https://registry.npmjs.org/next/16.5.3) (>=20.9.0), the reviewed build packages and npm 10.9.3. Both React pins satisfy Next's declared peers. React DOM needs React ^19.3.1. Use TypeScript 5.9.3 initially to avoid introducing the newer native compiler during setup. The actual build and type checks remain pending.
- The local npm bundles tar 6.2.1 and minimatch 9.0.5. Their versions match [tar](https://github.com/advisories/GHSA-34x7-hfp2-rc4v) and [minimatch](https://github.com/advisories/GHSA-7r86-cg39-jmmj) advisories. The [duplicate npm advisory](https://github.com/advisories/GHSA-3966-f6p6-2qr9) was withdrawn. Component matches alone do not establish application exposure. Node also predates the [December security fixes](https://nodejs.org/en/blog/vulnerability/december-2026-security-releases). Recommend separate approval for the signed-checksum-verified [Node 22.24.0 Windows x64 ZIP](https://nodejs.org/en/download/archive/v22.24.0) on D: with its bundled [npm 10.9.9](https://registry.npmjs.org/npm/10.9.9) (tar ^7.5.22, minimatch ^9.0.9). Recheck the actual bundle. Leave global installations and system PATH untouched.
- Python 3.13.7 meets all 27 reviewed Requires-Python constraints. It predates [3.13.17](https://www.python.org/downloads/release/python-31317/) and [3.13.18 fixes](https://www.python.org/downloads/release/python-31318/). The latter is source-only. Decide how to handle interpreter updates before running the API. Keep current 3.13 compatibility planning separate from a runtime change. No compiler or interpreter installation is proposed in the package commands.
- User pip is 26.2.1. New venvs would seed [pip 25.2](https://pypi.org/pypi/pip/25.2/json), which has multiple vulnerability records. Propose creating the venv without pip and using existing pip to install only [pip 26.3.1](https://pypi.org/pypi/pip/26.3.1/json) (MIT) into it by wheel hash. No global upgrade. Revalidate the hash before use.
- Reviewed [Next.js Windows](https://github.com/advisories/GHSA-p293-qw3h-jr36), [proxy](https://github.com/vercel/next.js/security/advisories/GHSA-v3w4-h9c5-whmh) and [React server component](https://react.dev/blog/2025/12/11/denial-of-service-and-source-code-exposure-in-react-server-components) advisories. The Next pin exceeds the cited 16.3.3 and 16.5.2 fixes. Keep API authorization independent of proxy routing. Next pins its own PostCSS 8.5.23, alongside the web build's 8.5.35. Both were checked separately.
- Read-only [GitHub Advisory Database](https://docs.github.com/en/rest/security-advisories/global-advisories) queries for the 47 candidate npm versions returned no active reviewed matches. PyPI JSON returned empty vulnerability lists for the 27 Python candidates. This screening cannot certify security. Check the actual locks, bundled code, optional packages, advisories and licenses again before installing. No npm audit submission or uploaded workspace inventory.
- Registry manifests showed no preinstall/install/postinstall hooks in the 47 candidates. csstype declares a prepublish hook invoking npm in tests, lightningcss declares prepare via patch-package and enhanced-resolve declares prepare via husky. Do not run these. Project .npmrc disables automatic lifecycle scripts, audit submission, funding prompts and update checks. Review dependencies explicitly. Retain script blocking during [npm ci](https://docs.npmjs.com/cli/v10/commands/npm-ci/). Stop on missing native binaries or unexpected scripts. Only allow [hashed binary wheels](https://pip.pypa.io/en/stable/topics/secure-installs/) for Python. No package archives were inspected or executed.
- Review redistribution obligations before release. Examples include [Sharp's Windows binary](https://registry.npmjs.org/@img/sharp-win32-x64/0.35.6) (Apache-2.0 AND LGPL-3.0-or-later), caniuse-lite (CC-BY-4.0), lightningcss and certifi (MPL-2.0). Other transitive declarations include MIT, Apache-2.0, BSD, ISC, PSF-2.0 and BlueOak-1.0.0. This is metadata review only. FastAPI includes opentelemetry-api. Do not install an SDK, exporter or auto-instrumentation. [API-only behavior](https://opentelemetry.io/docs/specs/otel/library-guidelines/) still needs offline verification in M1.2.

## Metadata inventory and size estimates

Public GET requests used `https://registry.npmjs.org/<package>/<version>`, `https://pypi.org/pypi/<package>/<version>/json` and `https://api.github.com/advisories?ecosystem=npm&type=reviewed&affects=<names-and-versions>`. Candidate selection followed direct pins, matching version ranges and Windows x64 optional packages. This lightweight traversal does not reproduce npm hoisting or pip resolution. Versions below capture the review date. Re-review any changed result.

Windows npm candidates beyond the ten direct pins, including optional binaries:

```text
postcss@8.5.23 @next/env@16.5.3 styled-jsx@5.1.6
@swc/helpers@0.5.24 caniuse-lite@1.0.30001835 baseline-browser-mapping@2.11.45
@next/safe-image-optimization@0.0.5 sharp@0.35.6 @next/swc-win32-x64-msvc@16.5.3
scheduler@0.28.0 @alloc/quick-lru@5.3.0 @tailwindcss/node@4.3.5
@tailwindcss/oxide@4.3.5 undici-types@6.21.0 csstype@3.2.4
nanoid@3.3.20 picocolors@1.1.1 source-map-js@1.3.0
client-only@0.0.1 @next/safe-image-optimization-win32-x64-msvc@0.0.5 semver@7.8.6
@img/colour@1.1.0 detect-libc@2.1.2 @img/sharp-win32-x64@0.35.6
jiti@2.7.0 lightningcss@1.33.0 magic-string@1.5.1
enhanced-resolve@5.27.3 @jridgewell/remapping@2.3.5 @tailwindcss/oxide-win32-x64-msvc@4.3.5
lightningcss-win32-x64-msvc@1.33.0 @jridgewell/sourcemap-codec@1.6.0 tapable@2.3.6
graceful-fs@4.2.12 @jridgewell/gen-mapping@0.3.13 @jridgewell/trace-mapping@0.3.31
@jridgewell/resolve-uri@3.1.3
```

Python candidates beyond the seven direct pins, evaluated with CPython 3.13's Windows markers, supported tags and dependency specifiers:

```text
anyio 4.16.0, certifi 2026.11.20, httpcore 1.0.9, idna 3.22
colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0
starlette 1.11.2, typing-extensions 4.16.0, typing-inspection 0.4.5
annotated-doc 0.0.7, opentelemetry-api 1.46.2, click 8.5.1, h11 0.16.0
annotated-types 0.8.0, pydantic-core 2.50.5, Mako 1.4.3, MarkupSafe 3.0.4
```

[SQLAlchemy](https://pypi.org/project/SQLAlchemy/2.1.10/#files), [pydantic-core](https://pypi.org/project/pydantic-core/2.50.5/#files) and [MarkupSafe](https://pypi.org/project/MarkupSafe/3.0.4/#files) offer cp313-cp313-win_amd64 wheels. Other selected wheels are universal. The plain synchronous SQLAlchemy candidate does not require the asyncio extra.

| Component | Registry metadata | Planning allowance |
|---|---|---|
| Web dependencies | 399,000,378 bytes, sum of reported unpacked sizes | 450–700 MiB installed |
| Python | 8,569,161 bytes compressed wheels plus 1,951,159 bytes bootstrap pip | 60–120 MiB installed including venv |
| Temporary files and caches | Unmeasured | Reserve 0.5–1 GiB extra |

Allow approximately 2 GiB on D: for setup excluding runtime upgrades and future builds. Keep the existing 5 GB source/dependency/build allowance. Measure actual use later. No models, browser binaries, service fees or hosted CI required.

## Proposed PowerShell commands after approval only

Run sequentially from the repository root after review of the toolchain, free memory and disk. Stop on any failure. Use a fresh session with the approved Python and npm selected and no extra indexes, credentials or custom registries. Verify executable versions and paths first. Require absent .venv, node_modules and lockfiles for this first setup. Preserve any existing work. The cache and temporary paths below are session-local.

```powershell
Get-Command node, npm.cmd, python
node --version
npm.cmd --version
python --version
python -m pip --version
New-Item -ItemType Directory -Force -Path .cache/tmp, .cache/npm, .cache/pip
$env:TEMP = (Resolve-Path .cache/tmp).Path
$env:TMP = $env:TEMP
$env:NEXT_TELEMETRY_DISABLED = '1'
npm.cmd install --package-lock-only --ignore-scripts --no-audit --no-fund --cache .cache/npm --registry=https://registry.npmjs.org/
```

Review package-lock.json for approved registry origins, integrity, native binaries, engine/peer ranges, lifecycle scripts, licenses and advisories. The only expected local link is the private workspace. Confirm sufficient memory before proceeding. [npm ci](https://docs.npmjs.com/cli/v10/commands/npm-ci/) removes existing node_modules, so use a fresh workspace with no preexisting dependency directory.

```powershell
npm.cmd ci --ignore-scripts --no-audit --no-fund --cache .cache/npm --registry=https://registry.npmjs.org/
npm.cmd ls --all
python -m venv --without-pip .venv
'pip==26.3.1 --hash=sha256:5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb' | Set-Content -Encoding ascii .cache/pip-bootstrap.txt
python -m pip --isolated --disable-pip-version-check --python .venv install --cache-dir .cache/pip --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r .cache/pip-bootstrap.txt
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --ignore-installed --only-binary=:all: --cache-dir .cache/pip --index-url https://pypi.org/simple --report .cache/pip-plan.json -r apps/api/requirements-dev.in
```

Compare every item in the pip report to the reviewed candidates and PyPI wheel hashes. Confirm HTTPS files.pythonhosted.org wheels, versions, dependencies, licenses and advisory status. Stop on discrepancies. Generate a platform-specific lock from the approved report only. Keep potentially machine-specific reports ignored.

```powershell
$plan = Get-Content -Raw .cache/pip-plan.json | ConvertFrom-Json
$lines = foreach ($item in $plan.install) {
    $hash = $item.download_info.archive_info.hashes.sha256
    if ($hash -notmatch '^[a-f0-9]{64}$') { throw 'Missing wheel hash' }
    '{0}=={1} --hash=sha256:{2}' -f $item.metadata.name, $item.metadata.version, $hash
}
$lines | Sort-Object | Set-Content -Encoding ascii apps/api/requirements-win-py313.lock
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --cache-dir .cache/pip --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r apps/api/requirements-win-py313.lock
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -c "import fastapi, uvicorn, pydantic, sqlalchemy, alembic, httpx, pytest, sqlite3"
node -e "for (const name of ['next','react','react-dom','typescript','tailwindcss','@tailwindcss/postcss']) console.log(require.resolve(name,{paths:['./apps/web']}))"
python -I -B -m unittest discover -s tests -p test_workspace.py -v
```

Review generated locks for inclusion in Git. Verify clean reproduction in a separate disposable location within the approved storage and memory limits. Record measured disk deltas, tool versions, checks and failures. End at M1.1. M1.2 requires explicit authorization.
