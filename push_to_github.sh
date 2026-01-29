#!/bin/bash
# Script to push SQLite Data Quality Checker to GitHub
# Repository: https://github.com/nachic/DBCheck

set -e  # Exit on error

REPO_URL="https://github.com/nachic/DBCheck.git"

echo "=========================================="
echo "Pushing to GitHub: $REPO_URL"
echo "=========================================="
echo ""

# Check if xcrun error exists
if git --version 2>&1 | grep -q "xcrun"; then
    echo "⚠️  WARNING: xcrun error detected!"
    echo "   Please run: xcode-select --install"
    echo "   Or: sudo xcode-select --reset"
    echo ""
    echo "   Then run this script again."
    exit 1
fi

# Initialize git if needed
if [ ! -d .git ]; then
    echo "📦 Initializing git repository..."
    git init
fi

# Check if remote exists
if ! git remote get-url origin >/dev/null 2>&1; then
    echo "🔗 Adding remote repository..."
    git remote add origin "$REPO_URL"
else
    echo "🔗 Updating remote repository URL..."
    git remote set-url origin "$REPO_URL"
fi

# Configure git user if not set
if [ -z "$(git config user.name)" ]; then
    echo ""
    echo "⚠️  Git user.name not configured"
    echo "   Run: git config user.name 'Your Name'"
fi

if [ -z "$(git config user.email)" ]; then
    echo ""
    echo "⚠️  Git user.email not configured"
    echo "   Run: git config user.email 'your.email@example.com'"
fi

# Add all files
echo ""
echo "📝 Adding files to git..."
git add .

# Check if there are changes to commit
if git diff --staged --quiet; then
    echo "   No changes to commit."
else
    echo "💾 Committing changes..."
    git commit -m "Initial commit: SQLite Data Quality Checker application

- Database generator with synthetic test data
- YAML-based configuration parser
- Column name inference for automatic validation
- Data quality checker with validity, completeness, uniqueness metrics
- Normalization analyzer (1NF, 2NF, 3NF)
- HTML report generator with charts
- CLI interface with generate-db and check commands"
fi

# Push to GitHub
echo ""
echo "🚀 Pushing to GitHub..."
git branch -M main 2>/dev/null || true
git push -u origin main

echo ""
echo "✅ Successfully pushed to GitHub!"
echo "   Repository: $REPO_URL"
