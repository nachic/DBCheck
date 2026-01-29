#!/bin/bash
# Git setup script for SQLite Data Quality Checker

echo "Setting up git repository..."

# Initialize git repository
git init

# Configure git user (if not already set)
if [ -z "$(git config user.name)" ]; then
    echo "Please set your git user name:"
    read -p "Enter your name: " git_name
    git config user.name "$git_name"
fi

if [ -z "$(git config user.email)" ]; then
    echo "Please set your git user email:"
    read -p "Enter your email: " git_email
    git config user.email "$git_email"
fi

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: SQLite Data Quality Checker application

- Database generator with synthetic test data
- YAML-based configuration parser
- Column name inference for automatic validation
- Data quality checker with validity, completeness, uniqueness metrics
- Normalization analyzer (1NF, 2NF, 3NF)
- HTML report generator with charts
- CLI interface with generate-db and check commands"

echo ""
echo "✓ Git repository initialized and committed!"
echo ""
echo "To push to a remote repository, run:"
echo "  git remote add origin <your-repo-url>"
echo "  git branch -M main"
echo "  git push -u origin main"
