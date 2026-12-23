"""Offline checks for the repository defaults. No application dependencies."""

import json
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class WorkspaceTests(unittest.TestCase):
    def test_local_example(self):
        config = {}
        for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                key, value = line.split("=", 1)
                self.assertNotIn(key, config)
                config[key] = value
        self.assertEqual(config, {
            "OPENREACH_WEB_HOST": "127.0.0.1",
            "OPENREACH_WEB_PORT": "3000",
            "OPENREACH_API_HOST": "127.0.0.1",
            "OPENREACH_API_PORT": "8765",
            "OPENREACH_DATA_DIR": "./data",
            "OPENREACH_PROFILE": "lite",
            "OPENREACH_TEST_WORKERS": "1",
            "OPENREACH_EXTERNAL_INTEGRATIONS_ENABLED": "false",
            "OPENREACH_OLLAMA_ENABLED": "false",
            "OPENREACH_OLLAMA_URL": "http://127.0.0.1:11434",
            "OPENREACH_CLOUD_AI_ENABLED": "false",
            "OPENREACH_BUDGET_INR": "0",
        })

    def test_git_boundaries(self):
        private = {
            ".env", ".env.local", "apps/web/.env.production", "apps/api/.env",
            ".secrets/session", "cert.pfx", "data/source.csv", "apps/api/data/raw.txt",
            "backups/copy.zip", "exports/report.md", "models/model.gguf",
            "research.sqlite3-wal", "research.db-shm", "debug.log", ".cache/pip/file",
            ".venv/pyvenv.cfg", "node_modules/test", "apps/web/.vite/deps/test",
            "apps/web/dist/index.html", "apps/web/dist/assets/main.js",
            "apps/web/.env.local", "apps/web/.env.production",
        }
        public = {
            ".env.example", "apps/api/app/models/project.py", "pnpm-lock.yaml", "pnpm-workspace.yaml",
            "apps/api/requirements-win-py313.lock", "apps/api/requirements-win-py314.lock",
            "apps/web/package.json", "apps/web/src/main.tsx", "apps/web/vite.config.ts",
        }
        result = subprocess.run(
            ["git", "check-ignore", "--no-index", "--stdin", "-z"], cwd=ROOT,
            input="\0".join(sorted(private | public)) + "\0",
            text=True, capture_output=True, check=True,
        )
        self.assertEqual(set(result.stdout.rstrip("\0").split("\0")), private)

    def test_vite_inventory(self):
        root = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(root["workspaces"], ["apps/web"])
        web = json.loads((ROOT / "apps/web/package.json").read_text(encoding="utf-8"))
        self.assertEqual(root["packageManager"], "pnpm@12.30.1")
        workspace = (ROOT / "pnpm-workspace.yaml").read_text().splitlines()
        for flag in ("pmOnFail: error", "runtimeOnFail: error", "ignoreScripts: true",
                     "verifyStoreIntegrity: true", "minimumReleaseAgeStrict: true"):
            self.assertIn(flag, workspace)
        self.assertNotIn("minimumReleaseAgeExclude:", workspace)
        self.assertEqual(set(web["dependencies"]), {"react", "react-dom", "lucide-react"})
        self.assertEqual(set(web["devDependencies"]), {
            "vite", "@vitejs/plugin-react", "typescript", "@types/node",
            "@types/react", "@types/react-dom", "tailwindcss", "@tailwindcss/vite",
        })
        self.assertEqual(web["dependencies"]["react"], web["dependencies"]["react-dom"])
        dev = web["devDependencies"]
        self.assertEqual(dev["tailwindcss"], dev["@tailwindcss/vite"])
        for manifest in (root, web):
            self.assertFalse({"preinstall", "install", "postinstall", "prepare"}
                             & manifest.get("scripts", {}).keys())

    def test_private_workspaces_and_exact_pins(self):
        inventory = (ROOT / "docs/M1_DEPENDENCIES.md").read_text(encoding="utf-8")
        direct = inventory.split("## Compatibility and security", 1)[0]
        for path in ("package.json", "apps/web/package.json"):
            manifest = json.loads((ROOT / path).read_text(encoding="utf-8"))
            self.assertIs(manifest["private"], True)
            for section in ("dependencies", "devDependencies"):
                for package, version in manifest.get(section, {}).items():
                    self.assertRegex(version, r"^\d+\.\d+\.\d+$")
                    self.assertIn(f"{package}@{version}", direct)
        for name in ("requirements.in", "requirements-dev.in"):
            for line in (ROOT / "apps/api" / name).read_text(encoding="utf-8").splitlines():
                if line and not line.startswith("#") and line != "-r requirements.in":
                    self.assertRegex(line, r"^[\w.-]+==\d+\.\d+\.\d+$")
                    self.assertIn(line, direct)
        settings = (ROOT / ".npmrc").read_text(encoding="utf-8").splitlines()
        self.assertIn("ignore-scripts=true", settings)
        self.assertIn("save-exact=true", settings)
        self.assertIn("audit=false", settings)
        self.assertIn("update-notifier=false", settings)
