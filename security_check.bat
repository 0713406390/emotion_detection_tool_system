@echo off
REM Security Check Script for Emotion Detection System (Windows)
REM Run this before deploying to production

echo.
echo 🔒 Running Security Checks...
echo.

set ERRORS=0
set WARNINGS=0

REM Check 1: .env file exists but not committed
echo 📋 Check 1: Environment file security...
if exist .env (
    git ls-files --error-unmatch .env >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo [31m❌ CRITICAL: .env file is tracked by git![0m
        echo    Run: git rm --cached .env
        set /a ERRORS+=1
    ) else (
        echo [32m✅ .env file not tracked by git[0m
    )
) else (
    echo [33m⚠️  WARNING: No .env file found[0m
    echo    Copy .env.example to .env and configure
    set /a WARNINGS+=1
)
echo.

REM Check 2: Secret key in production config
echo 📋 Check 2: Secret key configuration...
findstr /C:"CHANGE-THIS-TO-RANDOM-SECRET-KEY" production_config.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [33m⚠️  WARNING: Default secret key found in production_config.py[0m
    echo    Make sure to set SECRET_KEY environment variable
    set /a WARNINGS+=1
) else (
    echo [32m✅ No default secret key in production config[0m
)
echo.

REM Check 3: Debug mode check
echo 📋 Check 3: Debug mode in production...
findstr /C:"DEBUG = True" production_config.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [31m❌ CRITICAL: DEBUG = True found in production config![0m
    set /a ERRORS+=1
) else (
    echo [32m✅ DEBUG = False in production config[0m
)
echo.

REM Check 4: CORS configuration
echo 📋 Check 4: CORS configuration...
findstr /C:"CORS_ORIGINS.*=.*\*" production_config.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [33m⚠️  WARNING: CORS allows all origins (*)[0m
    echo    Set specific domains in production
    set /a WARNINGS+=1
) else (
    echo [32m✅ CORS configuration looks good[0m
)
echo.

REM Check 5: Git history for secrets
echo 📋 Check 5: Checking git history for leaked secrets...
git log --all --full-history -- .env >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [31m❌ CRITICAL: .env file found in git history![0m
    echo    Previous commits contain .env file
    echo    Consider using git-filter-repo to remove it
    set /a ERRORS+=1
) else (
    echo [32m✅ No .env file in git history[0m
)
echo.

REM Check 6: Environment variable example
echo 📋 Check 6: Environment variable documentation...
if exist .env.example (
    echo [32m✅ .env.example exists[0m
) else (
    echo [33m⚠️  WARNING: No .env.example file[0m
    set /a WARNINGS+=1
)
echo.

REM Check 7: .gitignore exists
echo 📋 Check 7: .gitignore configuration...
if exist .gitignore (
    findstr /C:".env" .gitignore >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo [32m✅ .env is in .gitignore[0m
    ) else (
        echo [31m❌ CRITICAL: .env not in .gitignore![0m
        set /a ERRORS+=1
    )
) else (
    echo [31m❌ CRITICAL: No .gitignore file![0m
    set /a ERRORS+=1
)
echo.

REM Summary
echo =================================
echo 📊 Security Check Summary
echo =================================
echo Errors:   %ERRORS%
echo Warnings: %WARNINGS%
echo.

if %ERRORS% GTR 0 (
    echo [31m❌ SECURITY ISSUES FOUND! Do not deploy until fixed.[0m
    exit /b 1
) else if %WARNINGS% GTR 0 (
    echo [33m⚠️  Some warnings found. Review before deploying.[0m
    exit /b 0
) else (
    echo [32m✅ All security checks passed![0m
    echo    Ready for deployment
    exit /b 0
)
