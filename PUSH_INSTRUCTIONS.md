# Instructions to Push to GitHub

Your repository is ready at: **https://github.com/nachic/DBCheck**

## Quick Fix for xcrun Error

If you're seeing the `xcrun: error: invalid active developer path` error, run:

```bash
xcode-select --install
```

Or:

```bash
sudo xcode-select --reset
```

## Push to GitHub

### Option 1: Use the Automated Script

```bash
./push_to_github.sh
```

### Option 2: Manual Commands

```bash
# Initialize git (if not already done)
git init

# Add remote repository
git remote add origin https://github.com/nachic/DBCheck.git

# Configure git user (if not already set)
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Add all files
git add .

# Commit
git commit -m "Initial commit: SQLite Data Quality Checker application"

# Push to GitHub
git branch -M main
git push -u origin main
```

## Files Being Pushed

The following files will be pushed:
- ✅ All Python source files (`.py`)
- ✅ `config.yaml` - Configuration file
- ✅ `requirements.txt` - Dependencies
- ✅ `README.md` - Documentation
- ✅ `.gitignore` - Excludes generated files

The following files are excluded (via `.gitignore`):
- ❌ `*.db` - Database files
- ❌ `*.html` - Generated reports
- ❌ `__pycache__/` - Python cache

## After Pushing

Once pushed, your repository will be available at:
**https://github.com/nachic/DBCheck**

You can view the code, share it, and continue development from there!
