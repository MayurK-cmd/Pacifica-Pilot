# Publishing Guide — PacificaPilot to PyPI & npm

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [PyPI Release (pip install pacificapilot)](#2-pypi-release)
   - [2.1 Prepare pyproject.toml](#21-prepare-pyprojecttoml)
   - [2.2 Build the package](#22-build-the-package)
   - [2.3 Upload to PyPI](#23-upload-to-pypi)
   - [2.4 Verify the install](#24-verify-the-install)
   - [2.5 Version bumps & re-releases](#25-version-bumps--re-releases)
3. [npm Release (npx pacificapilot)](#3-npm-release)
   - [3.1 Create the npm wrapper](#31-create-the-npm-wrapper)
   - [3.2 Publish to npm](#32-publish-to-npm)
   - [3.3 Verify the install](#33-verify-the-install)
4. [CI Automation (GitHub Actions)](#4-ci-automation)
5. [Troubleshooting](#5-troubleshooting)

---

## 1. Prerequisites

Before starting, make sure you have:

- **PyPI account** — Create one at https://pypi.org/account/register/
- **npm account** — Create one at https://www.npmjs.com/signup
- **Python 3.11+** installed locally
- **Node.js 18+** installed locally
- The project builds and runs locally (`python -m pytest tests/` passes)

### Install required tools

```bash
# PyPI tools
pip install --upgrade pip build twine

# npm tools
npm install -g npm
```

---

## 2. PyPI Release

### 2.1 Prepare `pyproject.toml`

Your `pyproject.toml` at the project root is the **single source of truth** for PyPI. Make sure these fields are filled:

```toml
[project]
name = "pacificapilot"
version = "0.1.0"                          # bump this on each release
description = "Terminal-native, non-custodial AI trading agent for Pacifica Perpetual Futures"
readme = "README.md"
requires-python = ">=3.11"
license = {text = "MIT"}
authors = [
    {name = "Your Name", email = "you@example.com"}
]
keywords = ["trading", "ai", "pacifica", "solana", "perpetual-futures"]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Operating System :: OS Independent",
]
```

**Important classifiers to add for discoverability:**

```toml
"Topic :: Office/Business :: Financial :: Investment",
"Topic :: Scientific/Engineering :: Artificial Intelligence",
```

### 2.2 Build the package

```bash
# Clean previous builds
rm -rf dist/ build/ *.egg-info/

# Build wheel + source distribution
python -m build

# Check what was produced
ls dist/
# Should show:
#   pacificapilot-0.1.0-py3-none-any.whl
#   pacificapilot-0.1.0.tar.gz
```

### 2.3 Upload to PyPI

```bash
# Upload to Test PyPI first (optional but recommended)
twine upload --repository-url https://test.pypi.org/legacy/ dist/*

# Install from Test PyPI to verify
pip install --index-url https://test.pypi.org/simple/ pacificapilot

# If everything works, upload to real PyPI
twine upload dist/*
```

**Note:** Twine will prompt for your PyPI username and password (or use API tokens — recommended).

#### Using API tokens (more secure)

Create a token at https://pypi.org/manage/account/token/ then:

```bash
# Set token as environment variable (or use a .env file)
export TWINE_USERNAME="__token__"
export TWINE_PASSWORD="pypi-your-token-here"

twine upload dist/*
```

### 2.4 Verify the install

```bash
# In a fresh terminal or virtual environment
pip install pacificapilot

# Test it
pacifica --help

# Should print:
# PacificaPilot CLI
# Usage:
#   pacifica init    - First-run setup wizard
#   pacifica start   - Start trading agent
```

### 2.5 Version bumps & re-releases

When you make changes and want to publish a new version:

1. **Update the version** in `pyproject.toml`:

```toml
version = "0.1.1"    # bump from 0.1.0 → 0.1.1
```

2. Also update `pacificapilot/__init__.py`:

```python
__version__ = "0.1.1"
```

3. **Rebuild & upload:**

```bash
rm -rf dist/ build/
python -m build
twine upload dist/*
```

**Version numbering convention:**
- `0.1.0` — first alpha release
- `0.1.1`, `0.1.2` — bug fixes
- `0.2.0` — new features
- `1.0.0` — stable release

---

## 3. npm Release

The npm package is a **thin wrapper** that detects the user's Python environment and runs `pacifica` via pipx or pip. It's not a JavaScript port — it just makes installation feel native for npm users.

### 3.1 Create the npm wrapper

Create a new directory for the npm package (can be a subdirectory of this repo or a separate repo):

```bash
mkdir pacificapilot-npm
cd pacificapilot-npm
```

#### `package.json`

```json
{
  "name": "pacificapilot",
  "version": "0.1.0",
  "description": "Terminal-native AI trading agent for Pacifica Perpetual Futures — with persistent memory, multi-provider AI, and natural language trading.",
  "keywords": ["trading", "ai", "pacifica", "solana", "perpetual-futures", "crypto"],
  "license": "MIT",
  "repository": {
    "type": "git",
    "url": "https://github.com/yourusername/pacificapilot"
  },
  "homepage": "https://github.com/yourusername/pacificapilot",
  "bugs": "https://github.com/yourusername/pacificapilot/issues",
  "bin": {
    "pacifica": "./bin/pacifica.js"
  },
  "preferGlobal": true,
  "engines": {
    "node": ">=18.0.0"
  },
  "os": ["darwin", "linux", "win32"]
}
```

#### `bin/pacifica.js`

```javascript
#!/usr/bin/env node

const { execSync, spawn } = require("child_process");
const path = require("path");
const fs = require("fs");

const PACKAGE_NAME = "pacificapilot";

function runPacifica() {
  // Try pipx-installed first, then pip-installed, then suggest install
  const paths = [
    { type: "pipx", cmd: getPipxPath() },
    { type: "pip", cmd: getPipPath() },
  ];

  for (const entry of paths) {
    if (entry.cmd) {
      const args = process.argv.slice(2);
      const child = spawn(entry.cmd, args, {
        stdio: "inherit",
        env: { ...process.env },
      });
      child.on("exit", (code) => process.exit(code));
      return;
    }
  }

  // Not installed — offer to install
  console.error(`
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   PacificaPilot is not installed yet.                        ║
║                                                              ║
║   Install it with:                                           ║
║                                                              ║
║     pipx install pacificapilot                               ║
║                                                              ║
║   Or:                                                        ║
║                                                              ║
║     pip install pacificapilot                                ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
`);
  process.exit(1);
}

function getPipxPath() {
  try {
    const output = execSync("pipx list --json 2>/dev/null || pipx list 2>/dev/null", {
      encoding: "utf-8",
      stdio: ["ignore", "pipe", "pipe"],
    });
    if (output.includes(PACKAGE_NAME)) {
      // pipx on Unix puts binaries in ~/.local/bin/
      const home = process.env.HOME || process.env.USERPROFILE;
      const candidate = path.join(home, ".local", "bin", "pacifica");
      if (fs.existsSync(candidate)) return candidate;
    }
  } catch {}
  return null;
}

function getPipPath() {
  try {
    // Check if the module can be imported
    execSync(`python -c "import pacificapilot" 2>/dev/null || python3 -c "import pacificapilot" 2>/dev/null`, {
      stdio: "ignore",
    });
    // Find the CLI entry point
    const whichCmd = process.platform === "win32" ? "where pacifica" : "which pacifica";
    try {
      return execSync(whichCmd, { encoding: "utf-8", stdio: ["ignore", "pipe", "pipe"] }).trim();
    } catch {
      return "pacifica"; // fallback — rely on PATH
    }
  } catch {}
  return null;
}

runPacifica();
```

#### `bin/` directory

```bash
chmod +x bin/pacifica.js
```

#### `.npmignore`

```
node_modules/
__pycache__/
*.pyc
.DS_Store
```

### 3.2 Publish to npm

```bash
# Login to npm
npm login

# Check package contents
npm pack --dry-run

# Publish
npm publish
```

### 3.3 Verify the install

```bash
# In a fresh terminal
npx pacificapilot --help

# Or install globally
npm install -g pacificapilot
pacifica --help
```

---

## 4. CI Automation (GitHub Actions)

### 4.1 Auto-publish to PyPI on tag

Create `.github/workflows/publish.yml`:

```yaml
name: Publish to PyPI

on:
  push:
    tags:
      - "v*"  # Triggers on tags like v0.1.0, v0.2.0

jobs:
  build-and-publish:
    name: Build and publish to PyPI
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write  # Required for trusted publishing

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install build tools
        run: |
          python -m pip install --upgrade pip
          pip install build twine

      - name: Build package
        run: python -m build

      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        # Uses trusted publishing — set up at:
        # https://pypi.org/manage/account/publishing/
```

**Before using this, set up trusted publishing on PyPI:**
1. Go to https://pypi.org/manage/account/publishing/
2. Add a new pending publisher
3. Enter your GitHub owner, repo name, and workflow name
4. Use `pypi-` prefix for environment name (leave blank for default)

### 4.2 Auto-publish to npm on tag

Add this to the same `.github/workflows/publish.yml` or create a separate one:

```yaml
  publish-npm:
    name: Build and publish to npm
    runs-on: ubuntu-latest
    needs: build-and-publish  # Run after PyPI succeeds
    if: github.repository == 'yourusername/pacificapilot'

    steps:
      - uses: actions/checkout@v4

      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: "20"
          registry-url: "https://registry.npmjs.org"

      - name: Publish to npm
        working-directory: ./pacificapilot-npm  # or wherever your npm wrapper lives
        run: npm publish
        env:
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

**Create an npm token:**
1. Go to https://www.npmjs.com/settings/~/tokens
2. Create a "Publish" token
3. Add it as a GitHub secret: `NPM_TOKEN`

---

## 5. Troubleshooting

### PyPI

| Problem | Fix |
|---|---|
| `twine upload` says "File already exists" | You can't re-upload the same version. Bump `version` in `pyproject.toml` and rebuild. |
| `pip install pacificapilot` installs old version | Make sure you uploaded to PyPI (not just Test PyPI). Check the version at `https://pypi.org/project/pacificapilot/` |
| Package name conflicts | Check if `pacificapilot` is available on PyPI first. If taken, rename to `pacificapilot-cli` or `pacificapilot-trader`. |
| `ModuleNotFoundError: pacificapilot` after install | Check `pyproject.toml` `[tool.setuptools.packages]` lists all subpackages correctly. Run `pip install -e .` locally to test before publishing. |

### npm

| Problem | Fix |
|---|---|
| `npm publish` says "Package name already taken" | Search npm for the name first. If taken, use a scoped package like `@yourusername/pacificapilot`. |
| "Unauthorized" on publish | Run `npm login` again. Check that your npm token has publish permissions. |
| `npx pacificapilot` doesn't find Python | The wrapper script expects Python on PATH. Make sure Python is installed and accessible from terminal. |
| Windows compatibility | The `bin/pacifica.js` uses `process.platform` to handle Windows paths (`where` instead of `which`). Test on Windows before publishing. |
| `postinstall` hook fails | The wrapper uses `preferGlobal: true` so users install with `-g`. Don't use `postinstall` hooks — they trigger on `npx` too and break if Python isn't available. |

### General

| Problem | Fix |
|---|---|
| `pip install -e ".[dev]"` fails | Make sure you have `pytest` and friends available. If behind a proxy, use `pip install -e ".[dev]" --no-build-isolation`. |
| `pacifica start` crashes immediately | Check `~/.pacificapilot/secrets.env` has the required keys. Run with `python -m pacificapilot.cli start` for full traceback. |
| Supermemory not connecting | Verify the key with `/apikey supermemory sm_...` inside the REPL. Check the dashboard at https://app.supermemory.ai |

---

## Quick Reference

```bash
# === PyPI ===
pip install --upgrade pip build twine
python -m build
twine upload dist/*

# === npm ===
cd pacificapilot-npm
npm publish

# === Git tag (triggers CI) ===
git tag v0.1.0
git push origin v0.1.0
```
