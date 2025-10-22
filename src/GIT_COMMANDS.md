# Git Commands to Update Your Repository

Follow these steps to push your code to GitHub:

## First Time Setup (if repository doesn't exist yet)

```bash
# Navigate to your project directory
cd /path/to/your/project

# Initialize git repository (if not already initialized)
git init

# Add all files
git add .

# Create initial commit
git commit -m "feat: v2.0.0 - Add API Integration System with read-only architecture

- Add comprehensive API integration system
- Implement 7 provider types (exchanges, custodians, blockchain)
- Create read-only enforcement at multiple layers
- Add IntegrationsPage with 3-tab interface
- Create visual architecture diagram component
- Add extensive documentation (API architecture, institution guide)
- Update README and CHANGELOG
- Fix accessibility issues in Sheet component
- Improve mobile responsiveness"

# Add your GitHub repository as remote (replace with your actual repo URL)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Push to GitHub
git push -u origin main
```

## If Repository Already Exists

```bash
# Navigate to your project directory
cd /path/to/your/project

# Check current status
git status

# Add all new and modified files
git add .

# Or add specific files/directories
git add App.tsx
git add components/IntegrationArchitectureDiagram.tsx
git add pages/IntegrationsPage.tsx
git add types/integrations.ts
git add utils/integrations/
git add guidelines/
git add README.md
git add CHANGELOG.md

# Check what will be committed
git status

# Commit with descriptive message
git commit -m "feat: v2.0.0 - Add API Integration System with read-only architecture

Major Features:
- API Integration system with 7 supported providers
- Read-only enforcement at type, adapter, and HTTP levels
- IntegrationsPage with management UI
- Visual architecture diagram component
- Comprehensive documentation (2 new guides)

Components:
- /types/integrations.ts - Integration type definitions
- /utils/integrations/ - BaseAdapter, CoinbaseAdapter, factory
- /pages/IntegrationsPage.tsx - Management interface
- /components/IntegrationArchitectureDiagram.tsx - Visual docs

Documentation:
- /guidelines/API_Integration_Architecture.md
- /guidelines/Institution_Integration_Guide.md
- Updated README.md with complete project overview
- Added CHANGELOG.md with version history

Fixes:
- Accessibility improvements in Sheet component
- JSX structure fixes in AlertsPage

Security:
- AES-256 credential encryption
- Complete audit trail architecture
- Rate limiting implementation
- Endpoint validation"

# Pull latest changes (if working with others)
git pull origin main

# Push to GitHub
git push origin main
```

## Creating a New Branch (Recommended for Features)

```bash
# Create and switch to a new branch
git checkout -b feature/api-integrations-v2

# Make your changes, then add and commit
git add .
git commit -m "feat: Add API Integration System"

# Push branch to GitHub
git push -u origin feature/api-integrations-v2

# Then create a Pull Request on GitHub to merge into main
```

## Tagging a Release

```bash
# Create a tag for version 2.0.0
git tag -a v2.0.0 -m "Version 2.0.0 - API Integration System

Major release featuring:
- Read-only API integration architecture
- 7 supported providers
- Comprehensive documentation
- Enhanced security features"

# Push tags to GitHub
git push origin v2.0.0

# Or push all tags
git push --tags
```

## Verify Your Push

After pushing, verify on GitHub:

1. Go to your repository: https://github.com/YOUR_USERNAME/YOUR_REPO_NAME
2. Check that all files are present
3. Verify the README.md is displaying correctly
4. Check the commit message

## Common Git Commands Reference

```bash
# Check status
git status

# View commit history
git log --oneline

# View changes
git diff

# Undo changes to a file (before staging)
git checkout -- filename

# Unstage a file
git reset HEAD filename

# Amend last commit message
git commit --amend -m "New message"

# View remote repositories
git remote -v

# Pull latest changes
git pull origin main

# Create a new branch
git checkout -b branch-name

# Switch branches
git checkout branch-name

# List all branches
git branch -a

# Delete a branch
git branch -d branch-name

# Merge a branch into current branch
git merge branch-name

# Stash changes temporarily
git stash

# Apply stashed changes
git stash pop
```

## Setting Up SSH (Recommended)

Instead of HTTPS, use SSH for easier authentication:

```bash
# Generate SSH key (if you don't have one)
ssh-keygen -t ed25519 -C "your_email@example.com"

# Start ssh-agent
eval "$(ssh-agent -s)"

# Add SSH key
ssh-add ~/.ssh/id_ed25519

# Copy public key (then add to GitHub Settings -> SSH Keys)
cat ~/.ssh/id_ed25519.pub

# Change remote to SSH
git remote set-url origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
```

## GitHub Repository Settings (Recommended)

After pushing, configure your repository:

1. **Add Description:**
   - "Regulatory crypto monitoring platform with read-only API integrations"

2. **Add Topics:**
   - `cryptocurrency`
   - `regulatory-compliance`
   - `monitoring`
   - `typescript`
   - `react`
   - `api-integration`
   - `read-only`
   - `fintech`

3. **Enable GitHub Pages** (if you want to host docs):
   - Settings → Pages
   - Source: Deploy from a branch
   - Branch: main, /docs

4. **Add Branch Protection Rules:**
   - Settings → Branches
   - Add rule for `main`
   - Require pull request reviews

5. **Add Issue Templates:**
   - Settings → Features → Issues → Set up templates
   - Bug report, Feature request

6. **Add License:**
   - Add file → Create new file → Name: "LICENSE"
   - Choose MIT License (or your preference)

## Troubleshooting

### If you get "Permission denied"
```bash
# Make sure you're authenticated
# For HTTPS, check credentials
# For SSH, check ssh-agent

# Test SSH connection
ssh -T git@github.com
```

### If you have merge conflicts
```bash
# Pull and resolve conflicts
git pull origin main

# Edit conflicting files
# Then add and commit
git add .
git commit -m "Resolve merge conflicts"
git push origin main
```

### If you accidentally committed sensitive data
```bash
# Remove from history (use with caution!)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch path/to/sensitive/file" \
  --prune-empty --tag-name-filter cat -- --all

# Force push (WARNING: This rewrites history)
git push origin --force --all
```

---

## Quick Commands for This Update

```bash
# Quick version (from your project root)
git add .
git commit -m "feat: v2.0.0 - API Integration System"
git push origin main
git tag -a v2.0.0 -m "v2.0.0 - API Integration System"
git push --tags
```

That's it! Your code will be on GitHub.
