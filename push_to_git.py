#!/usr/bin/env python3
"""
Python script to push code to GitHub repository.
This script attempts to work around xcrun issues.
"""

import subprocess
import sys
import os

REPO_URL = "https://github.com/nachic/DBCheck.git"

def run_command(cmd, check=True):
    """Run a git command and return the result."""
    try:
        # Set environment to minimize xcrun issues
        env = os.environ.copy()
        env['DEVELOPER_DIR'] = ''
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            env=env,
            cwd=os.getcwd()
        )
        
        # Filter out xcrun errors from output
        stdout = result.stdout
        stderr = result.stderr
        
        # Remove xcrun error lines
        if stderr:
            stderr_lines = [line for line in stderr.split('\n') 
                          if 'xcrun' not in line.lower() and line.strip()]
            stderr = '\n'.join(stderr_lines)
        
        if check and result.returncode != 0 and stderr:
            print(f"Error: {stderr}", file=sys.stderr)
            return False, stdout, stderr
        
        return result.returncode == 0, stdout, stderr
    except Exception as e:
        print(f"Exception running command: {e}", file=sys.stderr)
        return False, "", str(e)

def main():
    print("=" * 50)
    print("Pushing to GitHub: https://github.com/nachic/DBCheck")
    print("=" * 50)
    print()
    
    # Check if git is available
    success, _, _ = run_command("git --version", check=False)
    if not success:
        print("❌ Git is not available or not working properly.")
        print("   Please fix the xcrun error first:")
        print("   Run: xcode-select --install")
        sys.exit(1)
    
    # Initialize git if needed
    if not os.path.exists('.git'):
        print("📦 Initializing git repository...")
        success, stdout, stderr = run_command("git init")
        if success:
            print("   ✓ Git repository initialized")
        else:
            print(f"   ✗ Failed: {stderr}")
            sys.exit(1)
    
    # Add remote
    print("\n🔗 Setting up remote repository...")
    success, _, _ = run_command("git remote get-url origin", check=False)
    if not success:
        success, stdout, stderr = run_command(f"git remote add origin {REPO_URL}")
        if success:
            print("   ✓ Remote added")
        else:
            print(f"   ✗ Failed: {stderr}")
    else:
        success, stdout, stderr = run_command(f"git remote set-url origin {REPO_URL}")
        if success:
            print("   ✓ Remote updated")
        else:
            print(f"   ✗ Failed: {stderr}")
    
    # Check git config
    print("\n⚙️  Checking git configuration...")
    success, stdout, _ = run_command("git config user.name", check=False)
    if not success or not stdout.strip():
        print("   ⚠️  Git user.name not set")
        print("   Run: git config user.name 'Your Name'")
    
    success, stdout, _ = run_command("git config user.email", check=False)
    if not success or not stdout.strip():
        print("   ⚠️  Git user.email not set")
        print("   Run: git config user.email 'your.email@example.com'")
    
    # Add files
    print("\n📝 Adding files...")
    success, stdout, stderr = run_command("git add .")
    if success:
        print("   ✓ Files added")
    else:
        print(f"   ✗ Failed: {stderr}")
        sys.exit(1)
    
    # Check if there are changes
    success, stdout, _ = run_command("git diff --staged --quiet", check=False)
    if success:
        print("   ℹ️  No changes to commit")
    else:
        # Commit
        print("\n💾 Committing changes...")
        commit_msg = """Initial commit: SQLite Data Quality Checker application

- Database generator with synthetic test data
- YAML-based configuration parser
- Column name inference for automatic validation
- Data quality checker with validity, completeness, uniqueness metrics
- Normalization analyzer (1NF, 2NF, 3NF)
- HTML report generator with charts
- CLI interface with generate-db and check commands"""
        
        success, stdout, stderr = run_command(f'git commit -m "{commit_msg}"')
        if success:
            print("   ✓ Changes committed")
        else:
            print(f"   ✗ Failed: {stderr}")
            sys.exit(1)
    
    # Push
    print("\n🚀 Pushing to GitHub...")
    success, stdout, stderr = run_command("git branch -M main", check=False)
    
    success, stdout, stderr = run_command("git push -u origin main")
    if success:
        print("   ✓ Successfully pushed to GitHub!")
        print(f"\n✅ Repository available at: {REPO_URL}")
    else:
        print(f"   ✗ Push failed: {stderr}")
        print("\n   You may need to:")
        print("   1. Fix xcrun error: xcode-select --install")
        print("   2. Set up git credentials")
        print("   3. Or push manually using the commands in PUSH_INSTRUCTIONS.md")
        sys.exit(1)

if __name__ == "__main__":
    main()
