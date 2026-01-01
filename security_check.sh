#!/bin/bash

# Security Check Script for Emotion Detection System
# Run this before deploying to production

echo "🔒 Running Security Checks..."
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ERRORS=0
WARNINGS=0

# Check 1: .env file exists but not committed
echo "📋 Check 1: Environment file security..."
if [ -f ".env" ]; then
    if git ls-files --error-unmatch .env 2>/dev/null; then
        echo -e "${RED}❌ CRITICAL: .env file is tracked by git!${NC}"
        echo "   Run: git rm --cached .env"
        ERRORS=$((ERRORS + 1))
    else
        echo -e "${GREEN}✅ .env file not tracked by git${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  WARNING: No .env file found${NC}"
    echo "   Copy .env.example to .env and configure"
    WARNINGS=$((WARNINGS + 1))
fi
echo ""

# Check 2: Secret key in production config
echo "📋 Check 2: Secret key configuration..."
if grep -q "CHANGE-THIS-TO-RANDOM-SECRET-KEY" production_config.py; then
    echo -e "${YELLOW}⚠️  WARNING: Default secret key found in production_config.py${NC}"
    echo "   Make sure to set SECRET_KEY environment variable"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}✅ No default secret key in production config${NC}"
fi
echo ""

# Check 3: Debug mode check
echo "📋 Check 3: Debug mode in production..."
if grep -q "DEBUG = True" production_config.py; then
    echo -e "${RED}❌ CRITICAL: DEBUG = True found in production config!${NC}"
    ERRORS=$((ERRORS + 1))
else
    echo -e "${GREEN}✅ DEBUG = False in production config${NC}"
fi
echo ""

# Check 4: Check for hardcoded secrets
echo "📋 Check 4: Scanning for hardcoded secrets..."
SECRETS_FOUND=$(grep -r -i "password\s*=\s*['\"][^'\"]\+['\"]" --include="*.py" . | grep -v ".git" | grep -v "CHANGE-THIS" | wc -l)
if [ $SECRETS_FOUND -gt 0 ]; then
    echo -e "${RED}❌ CRITICAL: Possible hardcoded passwords found!${NC}"
    grep -r -i "password\s*=\s*['\"][^'\"]\+['\"]" --include="*.py" . | grep -v ".git" | grep -v "CHANGE-THIS"
    ERRORS=$((ERRORS + 1))
else
    echo -e "${GREEN}✅ No hardcoded passwords detected${NC}"
fi
echo ""

# Check 5: CORS configuration
echo "📋 Check 5: CORS configuration..."
if grep -q "CORS_ORIGINS.*=.*\*" production_config.py; then
    echo -e "${YELLOW}⚠️  WARNING: CORS allows all origins (*)${NC}"
    echo "   Set specific domains in production"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}✅ CORS configuration looks good${NC}"
fi
echo ""

# Check 6: Git history for secrets
echo "📋 Check 6: Checking git history for leaked secrets..."
if git log --all --full-history -- .env >/dev/null 2>&1; then
    echo -e "${RED}❌ CRITICAL: .env file found in git history!${NC}"
    echo "   Previous commits contain .env file"
    echo "   Consider using git-filter-repo to remove it"
    ERRORS=$((ERRORS + 1))
else
    echo -e "${GREEN}✅ No .env file in git history${NC}"
fi
echo ""

# Check 7: Dependencies security
echo "📋 Check 7: Checking for vulnerable dependencies..."
if command -v safety &> /dev/null; then
    safety check --file requirements.txt || {
        echo -e "${YELLOW}⚠️  WARNING: Vulnerable dependencies found${NC}"
        WARNINGS=$((WARNINGS + 1))
    }
else
    echo -e "${YELLOW}⚠️  WARNING: 'safety' not installed${NC}"
    echo "   Install with: pip install safety"
    WARNINGS=$((WARNINGS + 1))
fi
echo ""

# Check 8: Required environment variables
echo "📋 Check 8: Environment variable documentation..."
if [ -f ".env.example" ]; then
    echo -e "${GREEN}✅ .env.example exists${NC}"
else
    echo -e "${YELLOW}⚠️  WARNING: No .env.example file${NC}"
    WARNINGS=$((WARNINGS + 1))
fi
echo ""

# Summary
echo "================================="
echo "📊 Security Check Summary"
echo "================================="
echo -e "Errors:   ${RED}${ERRORS}${NC}"
echo -e "Warnings: ${YELLOW}${WARNINGS}${NC}"
echo ""

if [ $ERRORS -gt 0 ]; then
    echo -e "${RED}❌ SECURITY ISSUES FOUND! Do not deploy until fixed.${NC}"
    exit 1
elif [ $WARNINGS -gt 0 ]; then
    echo -e "${YELLOW}⚠️  Some warnings found. Review before deploying.${NC}"
    exit 0
else
    echo -e "${GREEN}✅ All security checks passed!${NC}"
    echo "   Ready for deployment"
    exit 0
fi
