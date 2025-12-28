// API utilities and mock API functions
import { mockAlerts, mockCases, mockInstitutions, mockTransactions, mockEntities, mockUsers, mockRules, mockSystemServices } from './mockData';

// Simulated API delay
const delay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

// Mock API functions
export const api = {
  auth: {
    login: async (email: string, password: string) => {
      await delay(500);
      // Mock authentication
      if (email && password) {
        return {
          token: 'mock-jwt-token',
          user: {
            id: 'USR-001',
            name: 'John Doe',
            email: email,
            role: 'Investigator',
          },
        };
      }
      throw new Error('Invalid credentials');
    },
    logout: async () => {
      await delay(200);
      return { success: true };
    },
  },
  
  alerts: {
    getAll: async () => {
      await delay(300);
      return mockAlerts;
    },
    getById: async (id: string) => {
      await delay(200);
      return mockAlerts.find(alert => alert.id === id);
    },
  },
  
  cases: {
    getAll: async () => {
      await delay(300);
      return mockCases;
    },
    getById: async (id: string) => {
      await delay(200);
      return mockCases.find(c => c.id === id);
    },
  },
  
  institutions: {
    getAll: async () => {
      await delay(300);
      return mockInstitutions;
    },
    getById: async (id: string) => {
      await delay(200);
      return mockInstitutions.find(inst => inst.id === id);
    },
  },
  
  transactions: {
    getAll: async () => {
      await delay(300);
      return mockTransactions;
    },
    getById: async (id: string) => {
      await delay(200);
      return mockTransactions.find(tx => tx.id === id);
    },
  },
  
  entities: {
    getAll: async () => {
      await delay(300);
      return mockEntities;
    },
    getById: async (id: string) => {
      await delay(200);
      return mockEntities.find(entity => entity.id === id);
    },
  },
  
  users: {
    getAll: async () => {
      await delay(300);
      return mockUsers;
    },
    getById: async (id: string) => {
      await delay(200);
      return mockUsers.find(user => user.id === id);
    },
  },
  
  rules: {
    getAll: async () => {
      await delay(300);
      return mockRules;
    },
    getById: async (id: string) => {
      await delay(200);
      return mockRules.find(rule => rule.id === id);
    },
  },
  
  system: {
    getServices: async () => {
      await delay(300);
      return mockSystemServices;
    },
  },
};

// WebSocket simulation
export class MockWebSocket {
  private listeners: { [key: string]: Function[] } = {};
  private interval: NodeJS.Timeout | null = null;

  constructor() {
    this.startSimulation();
  }

  on(event: string, callback: Function) {
    if (!this.listeners[event]) {
      this.listeners[event] = [];
    }
    this.listeners[event].push(callback);
  }

  off(event: string, callback: Function) {
    if (this.listeners[event]) {
      this.listeners[event] = this.listeners[event].filter(cb => cb !== callback);
    }
  }

  private emit(event: string, data: any) {
    if (this.listeners[event]) {
      this.listeners[event].forEach(callback => callback(data));
    }
  }

  private startSimulation() {
    // Simulate real-time updates every 10 seconds
    this.interval = setInterval(() => {
      // Simulate new transaction
      if (Math.random() > 0.5) {
        this.emit('transaction', {
          id: `TX-${Math.floor(Math.random() * 10000)}`,
          hash: `0x${Math.random().toString(16).substr(2, 40)}`,
          type: ['Trade', 'Transfer', 'Deposit', 'Withdrawal'][Math.floor(Math.random() * 4)],
          asset: ['BTC', 'ETH', 'USDT', 'XRP'][Math.floor(Math.random() * 4)],
          amount: Math.random() * 1000,
          from: `Wallet-${Math.random().toString(36).substr(2, 6)}`,
          to: `Wallet-${Math.random().toString(36).substr(2, 6)}`,
          timestamp: new Date().toISOString(),
          riskScore: Math.floor(Math.random() * 100),
          source: ['Binance', 'Coinbase', 'Kraken'][Math.floor(Math.random() * 3)],
        });
      }

      // Simulate new alert
      if (Math.random() > 0.7) {
        this.emit('alert', {
          id: `ALT-${Math.floor(Math.random() * 1000)}`,
          ruleName: ['Large Transaction Alert', 'Suspicious Pattern', 'High Frequency Trading'][Math.floor(Math.random() * 3)],
          source: ['Binance', 'Coinbase', 'Kraken'][Math.floor(Math.random() * 3)],
          asset: ['BTC', 'ETH', 'USDT'][Math.floor(Math.random() * 3)],
          severity: ['Critical', 'Warning', 'Info'][Math.floor(Math.random() * 3)],
          status: 'Open',
          time: new Date().toISOString(),
        });
      }
    }, 10000);
  }

  close() {
    if (this.interval) {
      clearInterval(this.interval);
    }
  }
}
