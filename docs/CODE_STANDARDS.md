# Code standards and static analysis

All Python code follows PEP 8 and Django conventions, checked automatically.

## Run the checks

```powershell
python scripts/check_code.py          # all static checks, exit code 0 = clean
python scripts/check_code.py --fix    # let Ruff fix what it safely can, then check
```

It runs four checks:

| Check | Command | What it catches |
|---|---|---|
| Code conventions | `ruff check .` | naming, unused code, likely bugs, security, complexity, missing type hints |
| Formatting | `ruff format --check .` | layout, quotes, line length (110) |
| Django system check | `python manage.py check` | broken settings, models, URLs, admin |
| Migrations | `python manage.py makemigrations --check --dry-run` | a model change without a migration |

Run it before every commit, together with the tests (`python scripts/test_report.py`).

## Rules (`pyproject.toml` → `[tool.ruff.lint]`)

| Group | Rules | Examples |
|---|---|---|
| PEP 8 layout and names | `E`, `W`, `N`, `I` | `PascalCase` classes, `snake_case` functions, sorted imports |
| Correctness | `F`, `B`, `A`, `ARG`, `PL` | unused imports or arguments, shadowed builtins, magic numbers, too many arguments |
| Type hints | `ANN` | every function in `apps/`, `config/`, `scripts/` has typed arguments and return |
| Safety | `S`, `BLE`, `DTZ`, `FBT` | security issues, catching every exception, time-zone-naive dates, unclear `True`/`False` arguments |
| Clean code | `SIM`, `C4`, `PIE`, `RET`, `RSE`, `FURB`, `FLY`, `PERF`, `ERA`, `T20`, `RUF`… | simpler expressions, no commented-out code, no stray `print()` |
| Frameworks | `DJ`, `PT` | Django model conventions, pytest style (`pytest.raises(..., match=...)`, one condition per `assert`) |

## Rules that are deliberately switched off (and why)

| Where | Rule | Reason |
|---|---|---|
| everywhere | `RUF012` | Django/DRF settings are class-level lists by design (`Meta.fields`, `list_display`) |
| `tests/` | `S101` | `assert` is how pytest checks results |
| `tests/` | `ANN` | tests and fixtures are typed by pytest, not by hand |
| `tests/` | `ARG001` | fixtures are often requested only for their side effect (e.g. loading the menu) |
| `tests/` | `PLR2004` | expected values in tests are meant to be literal (`"73 kr."`, `404`) |
| `tests/e2e/pages/` | `PLC0415` | pages that lead to each other import lazily to avoid circular imports |
| `apps/*/views.py`, commands | `ARG002` | Django passes `request` / `*args` to every view or command, used or not |
| `scripts/` | `T201`, `S603`, `S314` | command-line scripts print progress, run pytest, read pytest's own XML |
| `manage.py` | `PLC0415` | Django's standard `manage.py` imports inside `main()` |

Not enabled: docstrings on every function (`D`), copyright headers (`CPY`), and the
exception-message style rules (`TRY003`, `EM`). They add noise without making this project safer
or clearer. Docstrings are still written for modules, classes and anything non-obvious.

A single line can be excused with `# noqa: RULE - reason` only when the code must look that way
(for example `FakeCardGateway.charge` keeps arguments it ignores, because they are part of the
`PaymentGateway` interface).
