# Contributing to Regulatory Crypto Monitoring Platform

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to this project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Adding Integration Providers](#adding-integration-providers)
- [Testing](#testing)
- [Documentation](#documentation)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive experience for everyone. We expect all contributors to:

- Use welcoming and inclusive language
- Be respectful of differing viewpoints
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy towards others

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Git
- Code editor (VS Code recommended)
- Basic knowledge of React, TypeScript, and Tailwind CSS

### Setup Development Environment

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/regulatory-crypto-monitoring.git
cd regulatory-crypto-monitoring

# Install dependencies
npm install

# Start development server
npm run dev

# Open browser
# http://localhost:5173
```

### Project Structure

```
├── components/          # Reusable UI components
│   ├── ui/             # shadcn/ui components
│   ├── layouts/        # Layout components
│   └── ...             # Feature components
├── pages/              # Page components
├── contexts/           # React Context providers
├── types/              # TypeScript type definitions
├── utils/              # Utility functions
│   └── integrations/   # Integration adapters
├── styles/             # Global styles
└── guidelines/         # Documentation
```

## Development Workflow

### 1. Create a Feature Branch

```bash
# Update main branch
git checkout main
git pull origin main

# Create feature branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/bug-description
```

### 2. Make Your Changes

- Write clean, readable code
- Follow existing patterns
- Add comments for complex logic
- Update documentation as needed

### 3. Test Your Changes

```bash
# Run development server
npm run dev

# Test in multiple browsers
# Test responsive design (mobile, tablet, desktop)
# Test dark mode
# Test with different user roles
```

### 4. Commit Your Changes

```bash
git add .
git commit -m "feat: add new feature"
```

See [Commit Guidelines](#commit-guidelines) for commit message format.

### 5. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub.

## Coding Standards

### TypeScript

```typescript
// ✅ DO: Use explicit types
interface User {
  id: string;
  name: string;
  role: UserRole;
}

function getUser(id: string): User {
  // implementation
}

// ❌ DON'T: Use 'any'
function getUser(id: any): any {
  // avoid this
}
```

### React Components

```typescript
// ✅ DO: Use functional components with TypeScript
interface Props {
  title: string;
  onClose: () => void;
}

export function MyComponent({ title, onClose }: Props) {
  return <div>{title}</div>;
}

// ✅ DO: Destructure props
// ✅ DO: Use meaningful component names
// ✅ DO: Export function declarations
```

### Tailwind CSS

```typescript
// ✅ DO: Use Tailwind classes
<div className="flex items-center gap-4 p-4 bg-white dark:bg-gray-800 rounded-lg">

// ❌ DON'T: Use inline styles (unless absolutely necessary)
<div style={{ display: 'flex', padding: '16px' }}>

// ✅ DO: Group related classes
// Layout: flex items-center gap-4
// Spacing: p-4
// Colors: bg-white dark:bg-gray-800
// Border: rounded-lg

// ❌ DON'T: Use font size/weight classes unless requested
// The project uses default typography from globals.css
```

### File Naming

- Components: `PascalCase.tsx` (e.g., `IntegrationsPage.tsx`)
- Utilities: `camelCase.ts` (e.g., `mockData.ts`)
- Types: `camelCase.ts` or descriptive (e.g., `integrations.ts`)
- Styles: `kebab-case.css` (e.g., `globals.css`)

### Import Order

```typescript
// 1. React and external libraries
import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

// 2. UI components
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';

// 3. Custom components
import { DataTable } from '../components/DataTable';

// 4. Utils and types
import { mockData } from '../utils/mockData';
import { Integration } from '../types/integrations';

// 5. Icons
import { Plus, Edit, Trash } from 'lucide-react';
```

## Commit Guidelines

We use [Conventional Commits](https://www.conventionalcommits.org/) format:

```
type(scope): subject

body (optional)

footer (optional)
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, no logic change)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks

### Examples

```bash
# Simple feature
git commit -m "feat: add integration status badge"

# Feature with scope
git commit -m "feat(integrations): add Binance adapter"

# Bug fix
git commit -m "fix: resolve authentication redirect issue"

# Documentation
git commit -m "docs: update integration guide with examples"

# With body
git commit -m "feat: add bulk actions to alerts page

- Add select all checkbox
- Add bulk resolve action
- Add bulk assign action
- Update table component"

# Breaking change
git commit -m "feat!: change integration API structure

BREAKING CHANGE: Integration interface now requires accessLevel field"
```

## Pull Request Process

### Before Submitting

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] Documentation updated
- [ ] Commit messages follow convention
- [ ] Branch is up to date with main
- [ ] No console.log or debug code left
- [ ] Responsive design tested
- [ ] Dark mode tested

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Changes Made
- Change 1
- Change 2
- Change 3

## Testing
How to test these changes

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings
- [ ] Responsive design tested
- [ ] Dark mode tested
```

### Review Process

1. Automated checks run (linting, tests)
2. Maintainers review code
3. Address feedback if requested
4. Approval from at least one maintainer
5. Merge to main branch

## Adding Integration Providers

To add a new integration provider:

### 1. Add Provider Definition

Edit `/types/integrations.ts`:

```typescript
export const SUPPORTED_PROVIDERS: IntegrationProvider[] = [
  // ... existing providers
  {
    id: 'new-provider',
    name: 'New Provider Name',
    type: 'exchange', // or 'custodian', 'payment_processor', 'blockchain'
    description: 'Description of the provider',
    authMethod: 'api_key', // or 'oauth2', 'jwt', 'basic_auth'
    documentationUrl: 'https://docs.provider.com',
    supportedEndpoints: [
      {
        name: 'Get Accounts',
        path: '/api/v1/accounts',
        method: 'GET',
        rateLimit: 10,
        description: 'Retrieve account information'
      },
      // Add more endpoints
    ]
  }
];
```

### 2. Create Adapter

Create `/utils/integrations/NewProviderAdapter.ts`:

```typescript
import { BaseIntegrationAdapter } from './BaseAdapter';
import { Integration } from '../../types/integrations';

export class NewProviderAdapter extends BaseIntegrationAdapter {
  providerId = 'new-provider';
  name = 'New Provider Name';

  constructor(integration: Integration, credentials: any) {
    super(integration, credentials);
    this.baseUrl = 'https://api.provider.com';
  }

  async authenticate(credentials: any): Promise<boolean> {
    // Implement authentication
    return true;
  }

  async fetchTransactions(params: any): Promise<any[]> {
    // Implement transaction fetching
    return [];
  }

  async fetchAccounts(): Promise<any[]> {
    // Implement accounts fetching
    return [];
  }

  async fetchBalances(): Promise<any[]> {
    // Implement balances fetching
    return [];
  }

  mapTransactionData(rawData: any): any {
    // Map provider data to internal format
    return {};
  }

  mapAccountData(rawData: any): any {
    // Map provider data to internal format
    return {};
  }
}
```

### 3. Register in Factory

Edit `/utils/integrations/index.ts`:

```typescript
import { NewProviderAdapter } from './NewProviderAdapter';

export class IntegrationAdapterFactory {
  static createAdapter(integration: Integration, credentials: any): IntegrationAdapter {
    switch (integration.provider.id) {
      // ... existing cases
      case 'new-provider':
        return new NewProviderAdapter(integration, credentials);
      
      default:
        throw new Error(`Unknown provider: ${integration.provider.id}`);
    }
  }
}
```

### 4. Add Tests

Create tests for the new adapter (when testing is set up).

### 5. Update Documentation

Update `/guidelines/API_Integration_Architecture.md` with provider-specific details.

## Testing

### Manual Testing Checklist

- [ ] Test on Chrome, Firefox, Safari
- [ ] Test responsive design (mobile, tablet, desktop)
- [ ] Test dark mode toggle
- [ ] Test all user roles (if applicable)
- [ ] Test error states
- [ ] Test loading states
- [ ] Test empty states
- [ ] Test with mock data
- [ ] Test accessibility (keyboard navigation)

### Automated Testing (Coming Soon)

```bash
# Run unit tests
npm test

# Run tests with coverage
npm run test:coverage

# Run E2E tests
npm run test:e2e
```

## Documentation

### When to Update Documentation

- Adding new features
- Changing existing behavior
- Adding new integration providers
- Modifying API interfaces
- Security-related changes

### Documentation Files

- **README.md**: Project overview, installation, basic usage
- **CHANGELOG.md**: Version history and changes
- **CONTRIBUTING.md**: This file
- **/guidelines/**: Technical documentation and guides
- **Code Comments**: Complex logic, workarounds, TODOs

### Documentation Style

```typescript
// ✅ DO: Comment complex logic
/**
 * Validates integration configuration and enforces read-only access.
 * Throws an error if the integration has write permissions.
 * 
 * @param integration - The integration to validate
 * @returns true if valid
 * @throws Error if validation fails
 */
function validateIntegration(integration: Integration): boolean {
  // Implementation
}

// ✅ DO: Use JSDoc for functions
// ✅ DO: Explain "why" not "what"
// ❌ DON'T: Over-comment obvious code
```

## Questions?

- Check existing [documentation](/guidelines/)
- Search [existing issues](issues)
- Ask in pull request discussions
- Contact maintainers

## Recognition

Contributors will be recognized in:
- CHANGELOG.md
- GitHub contributors page
- Release notes (for significant contributions)

---

Thank you for contributing to the Regulatory Crypto Monitoring Platform! 🎉
