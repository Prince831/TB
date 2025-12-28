// Type definitions for the Regulatory Crypto Monitoring Platform

export type AlertSeverity = 'Critical' | 'Warning' | 'Info';
export type AlertStatus = 'Open' | 'Assigned' | 'Resolved';
export type CaseStatus = 'Open' | 'Under Review' | 'Closed';
export type InstitutionStatus = 'Pending' | 'Active' | 'Suspended';
export type EntityType = 'User' | 'Institution' | 'Address';
export type UserRole = 'Operator' | 'Investigator' | 'Admin' | 'Institution';
export type ServiceStatus = 'Online' | 'Offline' | 'Degraded';

export interface Alert {
  id: string;
  ruleName: string;
  source: string;
  asset: string;
  severity: AlertSeverity;
  status: AlertStatus;
  time: string;
  description?: string;
  relatedTransactions?: string[];
}

export interface Case {
  id: string;
  title: string;
  status: CaseStatus;
  assignee?: string;
  createdAt: string;
  updatedAt: string;
  alertCount: number;
  priority: AlertSeverity;
  description?: string;
}

export interface Institution {
  id: string;
  name: string;
  country: string;
  license: string;
  status: InstitutionStatus;
  transactionsToday: number;
  integrationType: string;
  onboardedAt: string;
}

export interface Transaction {
  id: string;
  hash: string;
  type: 'Trade' | 'Deposit' | 'Withdrawal' | 'Transfer';
  asset: string;
  amount: number;
  from: string;
  to: string;
  timestamp: string;
  riskScore: number;
  source: string;
}

export interface Entity {
  id: string;
  name: string;
  type: EntityType;
  riskScore: number;
  kycStatus: 'Verified' | 'Pending' | 'Failed';
  country?: string;
  linkedEntities: number;
  totalTransactions: number;
}

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  status: 'Active' | 'Inactive';
  lastLogin?: string;
  mfaEnabled: boolean;
}

export interface Rule {
  id: string;
  name: string;
  category: 'Transactional' | 'Behavioral' | 'Structural';
  severity: AlertSeverity;
  enabled: boolean;
  conditions: string;
  createdAt: string;
}

export interface SystemService {
  name: string;
  status: ServiceStatus;
  uptime: number;
  latency: number;
}
