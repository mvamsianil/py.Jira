# SETUP.md

This guide sets up the Python backend development environment for **py.Jira** on Windows using **PowerShell**.

It asks you for a virtual environment name, creates that environment inside the project folder, activates it, upgrades `pip`, and installs the initial application dependencies.

## 1. Prerequisites

Install Python 3.11 or later from:

<https://www.python.org/downloads/windows/>

During installation, enable **Add Python to PATH**. Open a new PowerShell window after installing Python.

Check the installation:

```powershell
python --version
py --version
```

You do **not** need to install SQLite separately. Python includes SQLite support, and the application will use a local database file.

## 2. Open the project folder

```powershell
Set-Location "C:\Dev\py.Jira"
```

Confirm that this is the project directory:

```powershell
Get-Location
```

## 3. Create and activate the virtual environment

Run the following block in PowerShell. It prompts for a virtual environment name; press Enter to accept `venv`.

```powershell
$VenvName = Read-Host "Enter virtual environment name [venv]"

if ([string]::IsNullOrWhiteSpace($VenvName)) {
    $VenvName = "venv"
}

if ($VenvName -notmatch '^[A-Za-z0-9._-]+$') {
    throw "Invalid environment name. Use only letters, numbers, dot, underscore, or hyphen."
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python was not found on PATH. Install Python 3.11+ and reopen PowerShell."
}

if (-not (Test-Path ".\pyproject.toml") -and -not (Test-Path ".\README.md")) {
    Write-Warning "The current folder does not look like the project root. Check that you are in C:\Dev\py.Jira."
}

if (-not (Test-Path ".\$VenvName")) {
    python -m venv $VenvName
} else {
    Write-Host "Virtual environment '$VenvName' already exists; reusing it."
}

$ActivateScript = Join-Path (Resolve-Path ".\$VenvName").Path "Scripts\Activate.ps1"

if (-not (Test-Path $ActivateScript)) {
    throw "Could not find the virtual environment activation script: $ActivateScript"
}

# This changes the execution policy for this PowerShell process only.
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
. $ActivateScript

Write-Host "Active Python:"
python --version
Write-Host "Virtual environment:"
$env:VIRTUAL_ENV
```

The environment is created in the project directory. For example, if you enter `venv`, its path will be `C:\Dev\py.Jira\venv`.

## 4. Upgrade pip

Run this after activating the virtual environment:

```powershell
python -m pip install --upgrade pip
```

## 5. Install the application libraries

```powershell
python -m pip install fastapi "uvicorn[standard]" sqlalchemy alembic pydantic-settings "python-jose[cryptography]" "pwdlib[argon2]" python-multipart
```

### What gets installed and why

| Package | Why it is included |
|---|---|
| `fastapi` | Framework for defining REST endpoints, request validation, and API documentation |
| `uvicorn[standard]` | ASGI server used to run the FastAPI application; the `standard` extra installs recommended performance and development dependencies |
| `sqlalchemy` | ORM and database toolkit for mapping Python models to SQLite tables and querying data |
| `alembic` | Database migration tool, used to create and apply versioned schema changes |
| `pydantic-settings` | Loads application configuration from environment variables and `.env` files, with validation |
| `python-jose[cryptography]` | JWT encoding and decoding support, with cryptographic dependencies |
| `pwdlib[argon2]` | Secure password hashing using the Argon2 password-hashing algorithm |
| `python-multipart` | Parses multipart form data and file uploads handled by FastAPI |

`pip` may also install supporting packages required by these libraries. Those are normal transitive dependencies.

### Standard-library components

These do not need a separate `pip install`:

- `sqlite3` — Python's built-in SQLite database driver.
- `venv` — creates isolated Python environments.
- `pathlib`, `os`, and other Python standard-library modules — available with Python.

## 6. Verify the installation

```powershell
python -m pip list
python -c "import fastapi, sqlalchemy, alembic; print('Core packages imported successfully')"
python -c "import sqlite3; print('SQLite version:', sqlite3.sqlite_version)"
```

You can also check the installed dependency tree:

```powershell
python -m pip check
```

## 7. Save the installed dependencies

Once the environment is set up, save the exact installed package versions:

```powershell
python -m pip freeze | Set-Content -Encoding UTF8 requirements.txt
```

This creates `requirements.txt` in the project root. Another developer can install those recorded versions in a new environment with:

```powershell
python -m pip install -r requirements.txt
```

Review and update `requirements.txt` whenever dependencies change.

## 8. Activate the environment in a future PowerShell session

Each new PowerShell window needs to activate the environment again. Replace `venv` below if you chose a different name:

```powershell
Set-Location "C:\Dev\py.Jira"
.\venv\Scripts\Activate.ps1
```

To leave the environment:

```powershell
deactivate
```

## 9. Database notes

The initial application uses SQLite, stored as a local file. No database server, cloud account, connection string, or database licence is required.

The planned database location is:

```text
C:\Dev\py.Jira\data\jira_app.db
```

The application code will create the `data` directory and database file when database initialization is implemented. This setup guide does not create the database yet.

## 10. Troubleshooting

### `python` is not recognized

Re-run the Python installer, enable **Add Python to PATH**, and open a new PowerShell window. You can also try the Windows Python launcher:

```powershell
py --version
```

### PowerShell says script execution is disabled

Run this in the current PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
```

Then activate the environment again. This is a process-scoped change and does not permanently change the machine's execution policy.

### Package installation fails

Confirm that the virtual environment is active and that the correct Python executable is being used:

```powershell
python -c "import sys; print(sys.executable)"
python -m pip --version
```

Then retry the installation command in section 5.

---

**Setup complete:** the local Python environment and initial backend dependencies are ready. Application implementation (API modules, models, migrations, tests, and frontend) is the next stage.
