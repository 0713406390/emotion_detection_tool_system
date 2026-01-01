# 🔒 Security Guide - Before Publishing

## ⚠️ CRITICAL: Never Commit These Files

Make sure these are in `.gitignore` (already configured):
- ✅ `.env` - Contains all your secrets
- ✅ `.env.local`
- ✅ `.env.production`
- ✅ `*.pem` - SSL certificates
- ✅ `*.key` - Private keys
- ✅ `credentials.json` - Cloud credentials
- ✅ `*.db` - Database files with user data

## 🔐 Step-by-Step Security Checklist

### 1. Generate a Strong Secret Key

**IMPORTANT:** Change the default SECRET_KEY before deploying!

```python
# Run this in Python to generate a secure secret key:
import secrets
print(secrets.token_hex(32))
```

Example output: `a7f9d8e6c4b2a1f0e9d8c7b6a5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6`

### 2. Create Your .env File (Never Commit This!)

Copy the example file:
```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Then edit `.env` with your real values:

```env
# PRODUCTION ENVIRONMENT VARIABLES
# ⚠️ NEVER COMMIT THIS FILE TO GIT!

# Flask Settings
FLASK_ENV=production
SECRET_KEY=a7f9d8e6c4b2a1f0e9d8c7b6a5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6

# Detection Settings
DETECTION_METHOD=deepface
CONFIDENCE_THRESHOLD=0.5

# CORS - Replace with your actual domain
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Logging
LOG_LEVEL=INFO
```

### 3. Verify .gitignore is Working

```bash
# Check what Git will track
git status

# Make sure .env is NOT in the list!
# If .env appears, add it to .gitignore immediately
```

### 4. Set Environment Variables in Production

**Don't hardcode secrets in your code!** Use environment variables:

#### Heroku:
```bash
heroku config:set SECRET_KEY="your-secret-key-here"
heroku config:set FLASK_ENV="production"
heroku config:set CORS_ORIGINS="https://yourdomain.com"
```

#### Azure:
```bash
az webapp config appsettings set \
  --resource-group YourResourceGroup \
  --name your-app-name \
  --settings SECRET_KEY="your-secret-key-here" \
                FLASK_ENV="production"
```

#### Google Cloud:
```bash
gcloud run deploy your-service \
  --set-env-vars SECRET_KEY="your-secret-key-here" \
  --set-env-vars FLASK_ENV="production"
```

#### AWS Elastic Beanstalk:
```bash
eb setenv SECRET_KEY="your-secret-key-here" FLASK_ENV="production"
```

### 5. Update Production Config

The `production_config.py` already uses environment variables:

```python
SECRET_KEY = os.environ.get('SECRET_KEY') or 'CHANGE-THIS-TO-RANDOM-SECRET-KEY-IN-PRODUCTION'
```

**Before deploying:**
1. Generate a new secret key (see step 1)
2. Set it as environment variable in your hosting platform
3. NEVER change the fallback value in the code to a real key

### 6. Enable Security Headers

Add to your production config or app.py:

```python
@app.after_request
def set_security_headers(response):
    """Add security headers to every response"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response
```

### 7. Disable Debug Mode in Production

**CRITICAL:** Flask debug mode exposes sensitive information!

Verify in production_config.py:
```python
DEBUG = False  # ✅ Already set!
```

### 8. Use HTTPS Only

**Camera access requires HTTPS in browsers!**

Most hosting platforms provide free SSL certificates:
- ✅ Heroku - Automatic SSL
- ✅ Azure - Free SSL with custom domain
- ✅ Google Cloud Run - Automatic SSL
- ✅ AWS - Use AWS Certificate Manager

### 9. Secure CORS Settings

**Don't use `*` in production!**

In `.env`:
```env
# ❌ Bad (allows any origin)
CORS_ORIGINS=*

# ✅ Good (specific domains only)
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### 10. Sanitize User Inputs

Already implemented for image uploads, but review:
- ✅ File size limits (16MB in production_config.py)
- ✅ File type validation (.jpg, .jpeg, .png only)
- ✅ No code execution from uploads

## 🛡️ Additional Security Measures

### Rate Limiting (Optional but Recommended)

Install flask-limiter:
```bash
pip install Flask-Limiter
```

Add to app.py:
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/detect', methods=['POST'])
@limiter.limit("10 per minute")
def detect_emotion():
    # Your code here
    pass
```

### Database Security (If You Add One)

```python
# Use parameterized queries (prevents SQL injection)
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))

# NEVER do this:
# cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")  # ❌ Vulnerable!
```

### Password Hashing (If You Add User Authentication)

```python
from werkzeug.security import generate_password_hash, check_password_hash

# Store hashed passwords, never plain text!
hashed = generate_password_hash('user_password')
```

### Content Security Policy

Add to security headers:
```python
response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'"
```

## 📋 Pre-Deployment Security Checklist

Run through this before publishing:

- [ ] Generated strong SECRET_KEY
- [ ] Created .env file (not committed)
- [ ] Verified .env is in .gitignore
- [ ] Set environment variables on hosting platform
- [ ] DEBUG = False in production
- [ ] Configured CORS with specific domains
- [ ] Enabled HTTPS
- [ ] Tested without .env file locally
- [ ] Removed any hardcoded credentials
- [ ] Removed console.log with sensitive data
- [ ] Added security headers
- [ ] Set up error logging (not displaying errors to users)
- [ ] Reviewed all API endpoints for security
- [ ] Tested rate limiting (if implemented)
- [ ] Changed all default passwords/keys
- [ ] Scanned code for sensitive data with tools

## 🔍 Security Testing

### Test for Exposed Secrets

```bash
# Check for accidentally committed secrets
git log -p | grep -i "password\|secret\|api_key"

# Use automated tools
pip install detect-secrets
detect-secrets scan
```

### Security Scanning Tools

```bash
# Python security checker
pip install safety
safety check

# Dependency vulnerabilities
pip install pip-audit
pip-audit
```

## 🚨 What to Do If You Accidentally Commit Secrets

If you accidentally committed secrets to git:

1. **Immediately revoke/change** the exposed credentials
2. **Never just delete the file** - it's still in git history!
3. **Use git-filter-repo** to remove from history:

```bash
# Install git-filter-repo
pip install git-filter-repo

# Remove file from entire history
git filter-repo --path .env --invert-paths

# Force push (⚠️ WARNING: rewrites history)
git push origin --force --all
```

4. **Generate new secrets** and set them as environment variables
5. **Consider the data exposed** - notify users if needed

## 📱 Production Environment Variables Reference

Store these securely in your hosting platform:

| Variable | Required | Example | Description |
|----------|----------|---------|-------------|
| `FLASK_ENV` | ✅ Yes | production | Environment mode |
| `SECRET_KEY` | ✅ Yes | (64 char hex) | Flask session security |
| `CORS_ORIGINS` | ✅ Yes | https://yourdomain.com | Allowed origins |
| `DETECTION_METHOD` | No | deepface | Detection backend |
| `CONFIDENCE_THRESHOLD` | No | 0.5 | Min confidence |
| `LOG_LEVEL` | No | INFO | Logging verbosity |
| `DATABASE_URL` | No* | postgres://... | Database connection |
| `REDIS_URL` | No* | redis://... | Cache/sessions |

*Required if you add database/caching features

## 🎓 Best Practices Summary

1. **Never commit secrets** - Use environment variables
2. **Use strong keys** - Minimum 32 characters, random
3. **HTTPS only** - Required for camera + security
4. **Limit CORS** - Specific domains, not `*`
5. **Disable debug** - In production
6. **Validate inputs** - All user data
7. **Update dependencies** - Regular security patches
8. **Monitor logs** - Watch for suspicious activity
9. **Rate limit APIs** - Prevent abuse
10. **Regular backups** - Protect user data

## 📞 Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Flask Security Guide](https://flask.palletsprojects.com/en/latest/security/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)

---

**Remember: Security is ongoing, not one-time! Keep dependencies updated and monitor for vulnerabilities.**

🔒 **Your app is already configured with security best practices - just follow this checklist before deploying!**
