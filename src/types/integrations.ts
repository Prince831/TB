// Integration types for connecting to external institution APIs

export type IntegrationStatus = 'active' | 'inactive' | 'error' | 'pending';
export type IntegrationType = 'exchange' | 'broker' | 'custodian' | 'blockchain' | 'payment_processor';
export type AuthMethod = 'api_key' | 'oauth2' | 'jwt' | 'basic_auth';
export type AccessLevel = 'read_only' | 'read_write'; // Platform enforces read_only

export interface APIEndpoint {
  name: string;
  path: string;
  method: 'GET' | 'POST';
  rateLimit?: number; // requests per minute
  description: string;
}

export interface IntegrationProvider {
  id: string;
  name: string;
  type: IntegrationType;
  logo?: string;
  description: string;
  supportedEndpoints: APIEndpoint[];
  authMethod: AuthMethod;
  documentationUrl: string;
}

export interface Integration {
  id: string;
  institutionId: string;
  institutionName: string;
  provider: IntegrationProvider;
  status: IntegrationStatus;
  accessLevel: AccessLevel; // Always 'read_only' for security
  createdAt: string;
  lastSync?: string;
  credentials: {
    encrypted: boolean;
    expiresAt?: string;
  };
  config: {
    syncInterval: number; // minutes
    enabledEndpoints: string[]; // subset of provider.supportedEndpoints
    webhookUrl?: string;
  };
  stats: {
    totalRequests: number;
    successfulRequests: number;
    failedRequests: number;
    lastError?: string;
  };
}

export interface DataMapping {
  sourceField: string;
  targetField: string;
  transform?: (value: any) => any;
}

export interface IntegrationAdapter {
  providerId: string;
  name: string;
  
  // Authentication
  authenticate(credentials: any): Promise<boolean>;
  refreshToken?(): Promise<void>;
  
  // Data fetching (read-only operations)
  fetchTransactions(params: {
    startDate?: string;
    endDate?: string;
    limit?: number;
    offset?: number;
  }): Promise<any[]>;
  
  fetchAccounts(): Promise<any[]>;
  fetchBalances(): Promise<any[]>;
  fetchUsers?(): Promise<any[]>;
  fetchTrades?(): Promise<any[]>;
  
  // Data transformation
  mapTransactionData(rawData: any): any;
  mapAccountData(rawData: any): any;
  
  // Health check
  testConnection(): Promise<boolean>;
  getStatus(): Promise<IntegrationStatus>;
}

// Audit log for all API access
export interface IntegrationAuditLog {
  id: string;
  integrationId: string;
  timestamp: string;
  endpoint: string;
  method: string;
  requestParams?: any;
  responseStatus: number;
  recordsRetrieved?: number;
  duration: number; // milliseconds
  userId: string;
  ipAddress: string;
  error?: string;
}

// Pre-configured providers
export const SUPPORTED_PROVIDERS: IntegrationProvider[] = [
  {
    id: 'coinbase-pro',
    name: 'Coinbase Pro',
    type: 'exchange',
    description: 'Connect to Coinbase Pro exchange for transaction monitoring',
    authMethod: 'api_key',
    documentationUrl: 'https://docs.pro.coinbase.com',
    supportedEndpoints: [
      {
        name: 'Get Accounts',
        path: '/accounts',
        method: 'GET',
        rateLimit: 10,
        description: 'Retrieve all trading accounts'
      },
      {
        name: 'Get Fills',
        path: '/fills',
        method: 'GET',
        rateLimit: 10,
        description: 'Retrieve filled orders (trades)'
      },
      {
        name: 'Get Transfers',
        path: '/transfers',
        method: 'GET',
        rateLimit: 10,
        description: 'Retrieve deposit and withdrawal history'
      }
    ]
  },
  {
    id: 'binance',
    name: 'Binance',
    type: 'exchange',
    description: 'Connect to Binance exchange API',
    authMethod: 'api_key',
    documentationUrl: 'https://binance-docs.github.io/apidocs',
    supportedEndpoints: [
      {
        name: 'Account Information',
        path: '/api/v3/account',
        method: 'GET',
        rateLimit: 20,
        description: 'Get current account information'
      },
      {
        name: 'Trade History',
        path: '/api/v3/myTrades',
        method: 'GET',
        rateLimit: 20,
        description: 'Get trades for a specific account'
      },
      {
        name: 'Deposit History',
        path: '/sapi/v1/capital/deposit/hisrec',
        method: 'GET',
        rateLimit: 5,
        description: 'Fetch deposit history'
      }
    ]
  },
  {
    id: 'kraken',
    name: 'Kraken',
    type: 'exchange',
    description: 'Connect to Kraken exchange API',
    authMethod: 'api_key',
    documentationUrl: 'https://docs.kraken.com/rest',
    supportedEndpoints: [
      {
        name: 'Account Balance',
        path: '/0/private/Balance',
        method: 'POST',
        rateLimit: 15,
        description: 'Retrieve all account balances'
      },
      {
        name: 'Trade History',
        path: '/0/private/TradesHistory',
        method: 'POST',
        rateLimit: 15,
        description: 'Get trade history'
      },
      {
        name: 'Ledger Info',
        path: '/0/private/Ledgers',
        method: 'POST',
        rateLimit: 15,
        description: 'Retrieve ledger information'
      }
    ]
  },
  {
    id: 'fireblocks',
    name: 'Fireblocks',
    type: 'custodian',
    description: 'Connect to Fireblocks digital asset custody platform',
    authMethod: 'jwt',
    documentationUrl: 'https://docs.fireblocks.com',
    supportedEndpoints: [
      {
        name: 'Get Vault Accounts',
        path: '/v1/vault/accounts',
        method: 'GET',
        rateLimit: 100,
        description: 'List all vault accounts'
      },
      {
        name: 'Get Transactions',
        path: '/v1/transactions',
        method: 'GET',
        rateLimit: 100,
        description: 'Query transaction history'
      },
      {
        name: 'Get Assets',
        path: '/v1/vault/assets',
        method: 'GET',
        rateLimit: 100,
        description: 'Get supported assets'
      }
    ]
  },
  {
    id: 'anchorage',
    name: 'Anchorage Digital',
    type: 'custodian',
    description: 'Connect to Anchorage Digital custody platform',
    authMethod: 'oauth2',
    documentationUrl: 'https://docs.anchorage.com',
    supportedEndpoints: [
      {
        name: 'Get Accounts',
        path: '/v1/accounts',
        method: 'GET',
        rateLimit: 50,
        description: 'List custody accounts'
      },
      {
        name: 'Get Transactions',
        path: '/v1/transactions',
        method: 'GET',
        rateLimit: 50,
        description: 'Fetch transaction history'
      }
    ]
  },
  {
    id: 'circle',
    name: 'Circle',
    type: 'payment_processor',
    description: 'Connect to Circle USDC payments API',
    authMethod: 'api_key',
    documentationUrl: 'https://developers.circle.com',
    supportedEndpoints: [
      {
        name: 'List Payments',
        path: '/v1/payments',
        method: 'GET',
        rateLimit: 100,
        description: 'List payment transactions'
      },
      {
        name: 'List Transfers',
        path: '/v1/transfers',
        method: 'GET',
        rateLimit: 100,
        description: 'List transfer history'
      }
    ]
  },
  {
    id: 'ethereum-node',
    name: 'Ethereum Node (Infura/Alchemy)',
    type: 'blockchain',
    description: 'Connect to Ethereum blockchain via RPC node',
    authMethod: 'api_key',
    documentationUrl: 'https://docs.infura.io',
    supportedEndpoints: [
      {
        name: 'Get Block',
        path: 'eth_getBlockByNumber',
        method: 'POST',
        rateLimit: 100,
        description: 'Retrieve block data'
      },
      {
        name: 'Get Transaction',
        path: 'eth_getTransactionByHash',
        method: 'POST',
        rateLimit: 100,
        description: 'Get transaction details'
      },
      {
        name: 'Get Logs',
        path: 'eth_getLogs',
        method: 'POST',
        rateLimit: 100,
        description: 'Query event logs'
      }
    ]
  }
];
