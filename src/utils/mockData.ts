// Mock data for the Regulatory Crypto Monitoring Platform

import { Alert, Case, Institution, Transaction, Entity, User, Rule, SystemService } from '../types';
import { Integration, SUPPORTED_PROVIDERS } from '../types/integrations';

// Mock Alerts
export const mockAlerts: Alert[] = [
  {
    id: 'ALT-001',
    ruleName: 'Large Transaction Alert',
    source: 'Binance',
    asset: 'BTC',
    severity: 'Critical',
    status: 'Open',
    time: '2025-01-20T14:30:00Z',
    description: 'Transaction exceeds threshold of $100,000',
    relatedTransactions: ['TX-12345', 'TX-12346']
  },
  {
    id: 'ALT-002',
    ruleName: 'Suspicious Pattern Detected',
    source: 'Coinbase',
    asset: 'ETH',
    severity: 'Warning',
    status: 'Assigned',
    time: '2025-01-20T13:15:00Z',
    description: 'Multiple small transactions in short time window',
  },
  {
    id: 'ALT-003',
    ruleName: 'High Frequency Trading',
    source: 'Kraken',
    asset: 'USDT',
    severity: 'Info',
    status: 'Resolved',
    time: '2025-01-20T10:00:00Z',
  },
];

// Mock Cases
export const mockCases: Case[] = [
  {
    id: 'CASE-001',
    title: 'Suspected Money Laundering - Large BTC Transfer',
    status: 'Under Review',
    assignee: 'John Investigator',
    createdAt: '2025-01-15T09:00:00Z',
    updatedAt: '2025-01-20T14:00:00Z',
    alertCount: 5,
    priority: 'Critical',
    description: 'Multiple large transactions from unverified source'
  },
  {
    id: 'CASE-002',
    title: 'KYC Verification Failure - Institution XYZ',
    status: 'Open',
    assignee: 'Sarah Compliance',
    createdAt: '2025-01-18T11:30:00Z',
    updatedAt: '2025-01-19T16:00:00Z',
    alertCount: 3,
    priority: 'Warning',
  },
  {
    id: 'CASE-003',
    title: 'Unusual Trading Pattern - ETH/USDT',
    status: 'Closed',
    createdAt: '2025-01-10T08:00:00Z',
    updatedAt: '2025-01-12T17:00:00Z',
    alertCount: 2,
    priority: 'Info',
  },
];

// Mock Institutions
export const mockInstitutions: Institution[] = [
  {
    id: 'INST-001',
    name: 'CryptoExchange Pro',
    country: 'USA',
    license: 'MSB-12345',
    status: 'Active',
    transactionsToday: 1523,
    integrationType: 'API Integration',
    onboardedAt: '2024-06-15'
  },
  {
    id: 'INST-002',
    name: 'Digital Assets Custodian',
    country: 'UK',
    license: 'FCA-67890',
    status: 'Active',
    transactionsToday: 892,
    integrationType: 'Direct Connection',
    onboardedAt: '2024-08-20'
  },
  {
    id: 'INST-003',
    name: 'BlockTrade Platform',
    country: 'Singapore',
    license: 'MAS-54321',
    status: 'Pending',
    transactionsToday: 0,
    integrationType: 'API Integration',
    onboardedAt: '2025-01-15'
  },
];

// Mock Transactions
export const mockTransactions: Transaction[] = [
  {
    id: 'TX-001',
    hash: '0x1a2b3c4d5e6f7g8h9i0j',
    type: 'Trade',
    asset: 'BTC',
    amount: 2.5,
    from: 'Wallet-ABC123',
    to: 'Wallet-XYZ789',
    timestamp: '2025-01-20T14:25:00Z',
    riskScore: 75,
    source: 'Binance'
  },
  {
    id: 'TX-002',
    hash: '0x9i8h7g6f5e4d3c2b1a0j',
    type: 'Withdrawal',
    asset: 'ETH',
    amount: 15.8,
    from: 'Exchange-Main',
    to: 'External-Wallet-456',
    timestamp: '2025-01-20T13:10:00Z',
    riskScore: 35,
    source: 'Coinbase'
  },
  {
    id: 'TX-003',
    hash: '0xabcdef1234567890abcd',
    type: 'Deposit',
    asset: 'USDT',
    amount: 50000,
    from: 'Bank-Transfer-001',
    to: 'Exchange-Cold-Wallet',
    timestamp: '2025-01-20T11:30:00Z',
    riskScore: 15,
    source: 'Kraken'
  },
];

// Mock Entities
export const mockEntities: Entity[] = [
  {
    id: 'ENT-001',
    name: 'John Trader',
    type: 'User',
    riskScore: 45,
    kycStatus: 'Verified',
    country: 'USA',
    linkedEntities: 3,
    totalTransactions: 156
  },
  {
    id: 'ENT-002',
    name: 'CryptoHedge Fund LLC',
    type: 'Institution',
    riskScore: 25,
    kycStatus: 'Verified',
    country: 'Cayman Islands',
    linkedEntities: 12,
    totalTransactions: 2341
  },
  {
    id: 'ENT-003',
    name: '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
    type: 'Address',
    riskScore: 85,
    kycStatus: 'Pending',
    linkedEntities: 5,
    totalTransactions: 89
  },
];

// Mock Users
export const mockUsers: User[] = [
  {
    id: 'USR-001',
    name: 'Admin User',
    email: 'admin@regmonitor.com',
    role: 'Admin',
    status: 'Active',
    lastLogin: '2025-01-20T14:00:00Z',
    mfaEnabled: true
  },
  {
    id: 'USR-002',
    name: 'John Investigator',
    email: 'john@regmonitor.com',
    role: 'Investigator',
    status: 'Active',
    lastLogin: '2025-01-20T13:45:00Z',
    mfaEnabled: true
  },
  {
    id: 'USR-003',
    name: 'Sarah Compliance',
    email: 'sarah@regmonitor.com',
    role: 'Operator',
    status: 'Active',
    lastLogin: '2025-01-20T09:30:00Z',
    mfaEnabled: false
  },
];

// Mock Rules
export const mockRules: Rule[] = [
  {
    id: 'RULE-001',
    name: 'Large Transaction Alert',
    category: 'Transactional',
    severity: 'Critical',
    enabled: true,
    conditions: 'amount > $100,000',
    createdAt: '2024-06-01'
  },
  {
    id: 'RULE-002',
    name: 'Suspicious Pattern Detection',
    category: 'Behavioral',
    severity: 'Warning',
    enabled: true,
    conditions: 'velocity > 10 txns/hour AND amount < $1,000',
    createdAt: '2024-06-15'
  },
  {
    id: 'RULE-003',
    name: 'High Risk Jurisdiction',
    category: 'Structural',
    severity: 'Warning',
    enabled: true,
    conditions: 'country IN (sanctioned_list)',
    createdAt: '2024-07-01'
  },
];

// Mock System Services
export const mockSystemServices: SystemService[] = [
  {
    name: 'API Gateway',
    status: 'Online',
    uptime: 99.99,
    latency: 45
  },
  {
    name: 'Database',
    status: 'Online',
    uptime: 100,
    latency: 12
  },
  {
    name: 'WebSocket Server',
    status: 'Online',
    uptime: 99.95,
    latency: 8
  },
  {
    name: 'Alert Engine',
    status: 'Online',
    uptime: 99.9,
    latency: 23
  },
  {
    name: 'Integration Service',
    status: 'Degraded',
    uptime: 98.5,
    latency: 156
  },
];

// Mock Integrations
export const mockIntegrations: Integration[] = [
  {
    id: 'INT-001',
    institutionId: 'INST-001',
    institutionName: 'CryptoExchange Pro',
    provider: SUPPORTED_PROVIDERS[0], // Coinbase Pro
    status: 'active',
    accessLevel: 'read_only',
    createdAt: '2024-06-15T10:00:00Z',
    lastSync: '2025-01-20T14:30:00Z',
    credentials: {
      encrypted: true,
      expiresAt: '2025-06-15T10:00:00Z'
    },
    config: {
      syncInterval: 15, // minutes
      enabledEndpoints: ['Get Accounts', 'Get Fills', 'Get Transfers'],
      webhookUrl: 'https://regmonitor.com/webhooks/coinbase-001'
    },
    stats: {
      totalRequests: 15234,
      successfulRequests: 15189,
      failedRequests: 45,
      lastError: undefined
    }
  },
  {
    id: 'INT-002',
    institutionId: 'INST-001',
    institutionName: 'CryptoExchange Pro',
    provider: SUPPORTED_PROVIDERS[1], // Binance
    status: 'active',
    accessLevel: 'read_only',
    createdAt: '2024-07-01T08:00:00Z',
    lastSync: '2025-01-20T14:25:00Z',
    credentials: {
      encrypted: true,
    },
    config: {
      syncInterval: 10,
      enabledEndpoints: ['Account Information', 'Trade History', 'Deposit History']
    },
    stats: {
      totalRequests: 28956,
      successfulRequests: 28912,
      failedRequests: 44
    }
  },
  {
    id: 'INT-003',
    institutionId: 'INST-002',
    institutionName: 'Digital Assets Custodian',
    provider: SUPPORTED_PROVIDERS[3], // Fireblocks
    status: 'active',
    accessLevel: 'read_only',
    createdAt: '2024-08-20T12:00:00Z',
    lastSync: '2025-01-20T14:20:00Z',
    credentials: {
      encrypted: true,
      expiresAt: '2025-08-20T12:00:00Z'
    },
    config: {
      syncInterval: 5,
      enabledEndpoints: ['Get Vault Accounts', 'Get Transactions', 'Get Assets']
    },
    stats: {
      totalRequests: 45678,
      successfulRequests: 45650,
      failedRequests: 28
    }
  },
  {
    id: 'INT-004',
    institutionId: 'INST-003',
    institutionName: 'BlockTrade Platform',
    provider: SUPPORTED_PROVIDERS[2], // Kraken
    status: 'pending',
    accessLevel: 'read_only',
    createdAt: '2025-01-15T09:00:00Z',
    credentials: {
      encrypted: true
    },
    config: {
      syncInterval: 20,
      enabledEndpoints: ['Account Balance', 'Trade History']
    },
    stats: {
      totalRequests: 0,
      successfulRequests: 0,
      failedRequests: 0
    }
  },
  {
    id: 'INT-005',
    institutionId: 'INST-002',
    institutionName: 'Digital Assets Custodian',
    provider: SUPPORTED_PROVIDERS[6], // Ethereum Node
    status: 'active',
    accessLevel: 'read_only',
    createdAt: '2024-09-01T14:00:00Z',
    lastSync: '2025-01-20T14:35:00Z',
    credentials: {
      encrypted: true
    },
    config: {
      syncInterval: 2,
      enabledEndpoints: ['Get Block', 'Get Transaction', 'Get Logs']
    },
    stats: {
      totalRequests: 125678,
      successfulRequests: 125234,
      failedRequests: 444,
      lastError: 'Rate limit exceeded at 14:15:23'
    }
  }
];
