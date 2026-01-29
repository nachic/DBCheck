#!/bin/bash
# Script to push to GitHub using Personal Access Token

REPO_URL="https://github.com/nachic/DBCheck.git"

echo "=========================================="
echo "Pushing to GitHub Repository"
echo "Repository: $REPO_URL"
echo "=========================================="
echo ""

# Check if token is provided as argument
if [ -z "$1" ]; then
    echo "Usage: ./push_with_token.sh <your_github_token>"
    echo ""
    echo "To create a token:"
    echo "1. Go to: https://github.com/settings/tokens"
    echo "2. Click 'Generate new token (classic)'"
    echo "3. Select 'repo' scope"
    echo "4. Copy the token and use it as argument"
    echo ""
    echo "Example: ./push_with_token.sh ghp_xxxxxxxxxxxx"
    exit 1
fi

TOKEN=$1

# Set remote URL with token
git remote set-url origin https://${TOKEN}@github.com/nachic/DBCheck.git

# Push
echo "Pushing to GitHub..."
git push -u origin main

# Reset remote URL (remove token for security)
git remote set-url origin https://github.com/nachic/DBCheck.git

echo ""
echo "✅ Push completed!"
