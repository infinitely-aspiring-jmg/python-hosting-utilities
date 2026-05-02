# AGENTS.md

This file provides instructions for OpenAI Codex and other coding agents working in this repository.

## Instruction Scope

- These instructions apply to the entire repository tree rooted at this file.
- If a more deeply nested `AGENTS.md` exists, its instructions take precedence for files under that nested path.
- Direct user, developer, or system instructions take precedence over this file.
- Agents should preserve user changes already present in the working tree unless explicitly asked to revert them.

## Setup

```bash
# Create venv and install dependencies
bash bin/init.sh
source .venv/bin/activate

# Install pre-commit hooks
pre-commit install
```

Copy `.example.env` to `.env` and populate with real values before running.

## Running

```bash
python -m hosting_utilities backup_site --site_name <site_name>
```

The `--site_name` argument controls which per-site env file is loaded from `environments/.<site_name>.env`. If that file doesn't exist, the CLI creates it from any values passed as flags.

## Linting and Formatting

```bash
ruff check .        # lint
ruff format .       # format
pre-commit run --all-files  # run all pre-commit hooks
```

Run formatting and linting after code changes when practical.

## Tests

```bash
python -m pytest tests/                              # all tests
python -m pytest tests/path/test_foo.py::test_name  # single test
```

Run the most relevant tests after code changes. If a change touches shared behavior, prefer the full test suite.

## Type Checking

```bash
pyright
```

Run type checking after changes to typed interfaces, models, or CLI argument handling.

## Development Notes

- Prefer existing project patterns over introducing new abstractions.
- Keep changes narrowly scoped to the requested task.
- Avoid committing secrets, `.env` files, per-site environment files, generated backup archives, or temporary `.part` files.
- Treat `environments/.<site_name>.env` files as local configuration and do not create real credential-bearing examples.

## Architecture

The tool is a CLI that securely fetches SSH credentials from 1Password and uses them to back up remote site files over SSH.

**Entry point:** `__main__.py` -> `cli.py:main()` (async). The CLI dispatches on the first positional arg (`sys.argv[1]`) as a subprogram name.

**1Password credential fetching (`op_utils.py`):** Supports two 1Password backends, tried in order:
- **Connect client** (`onepasswordconnectsdk`) - uses `OP_CONNECT_HOST` + `OP_CONNECT_TOKEN`
- **Service Account client** (`onepassword-sdk`) - uses `OP_SERVICE_ACCOUNT_TOKEN`

Either backend resolves to a vault/item identified by `OP_VAULT_NAME` + `OP_ITEM_NAME` env vars, mapping item field labels to environment variable names via `ENV_FIELD_MAP`.

**Per-site env files (`cli_utils.py`):** Each site has a file at `environments/.<site_name>.env`. On first run for a new site, the file is created from CLI flags. On subsequent runs, it is loaded automatically so flags are optional.

**Backup execution (`backup_site.py`):** SSHes into the remote host, runs `tar` to compress the target directory, and streams the result to a local `.tar.gz` file. If `REMOTE_PASSWORD` is set, `pexpect` (`scripts/run_command_with_prompt.py`) handles the password prompt interactively. After download, a `gunzip -t` integrity check runs before renaming from `.part` to final.

**`scripts/` module:** `scripts/run_command_with_prompt.py` lives at the repo root (not inside `hosting_utilities/`) and is imported as a top-level module: `from scripts.run_command_with_prompt import run_command_with_prompt`. This requires the repo root to be on `sys.path`, which `python -m hosting_utilities` ensures.

**Models (`models/`):** `CLIArgumentOptions` is a `TypedDict` for argparse argument metadata. `ConnectionDetailsSection` extends the 1Password SDK's `ItemSection` and declares the exact field labels the 1Password item must have: `user`, `server`, `port`, `Password`, `Remote Backup Directory`, `Local Destination Directory`. These labels are used as lookup keys when fetching credentials - a mismatch silently returns empty values.

**Constants (`constants/cli_arguments.py`):** Centralizes argparse argument definitions. `EXISTING_SUB_ENV_ARGS` (site name required, vault/item optional) is used for sites that already have an env file; `REQUIRED_NEW_SUB_ENV_ARGS` makes all args required for new sites.

## Environment Variables

| Variable | Purpose |
|---|---|
| `OP_CONNECT_HOST` | 1Password Connect server URL |
| `OP_CONNECT_TOKEN` | 1Password Connect API token |
| `OP_SERVICE_ACCOUNT_TOKEN` | 1Password Service Account token (alternative to Connect) |
| `OP_VAULT_NAME` | Vault containing the site credential item |
| `OP_ITEM_NAME` | 1Password item name holding SSH credentials |

Per-site files (`environments/.<site_name>.env`) override global env for `REMOTE_USER`, `REMOTE_HOST`, `REMOTE_SSH_PORT`, `REMOTE_PASSWORD`, `REMOTE_WP_CONTENT`, and `LOCAL_DEST_DIR`.
