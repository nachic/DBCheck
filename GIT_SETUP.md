# Git Setup Instructions

## Issue: xcrun Error

If you're encountering the `xcrun: error: invalid active developer path` error, you need to fix your macOS Command Line Tools first.

### Fix the xcrun Error

Run this command in your terminal:
```bash
xcode-select --install
```

Or if that doesn't work, reset the path:
```bash
sudo xcode-select --reset
```

## Setting Up Git Repository

### Option 1: Use the Setup Script

```bash
./setup_git.sh
```

### Option 2: Manual Setup

```bash
# Initialize git
git init

# Configure git (if not already set)
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Add all files
git add .

# Commit
git commit -m "Initial commit: SQLite Data Quality Checker application"

# Add remote repository (replace with your repo URL)
git remote add origin https://github.com/yourusername/your-repo.git

# Push to remote
git branch -M main
git push -u origin main
```

## Files Included

The `.gitignore` file has been created to exclude:
- Generated database files (*.db)
- Generated HTML reports (*.html)
- Python cache files (__pycache__)
- Virtual environments

## Next Steps

1. Fix the xcrun error (if present)
2. Run the setup script or manual commands above
3. Create a remote repository on GitHub/GitLab/etc.
4. Add the remote and push
