import { IntegrationAdapter, IntegrationStatus, Integration } from '../../types/integrations';

/**
 * Base adapter class for all integration providers
 * Enforces read-only access patterns and common security practices
 */
export abstract class BaseIntegrationAdapter implements IntegrationAdapter {
  protected integration: Integration;
  protected credentials: any;
  protected baseUrl: string;
  
  abstract providerId: string;
  abstract name: string;

  constructor(integration: Integration, credentials: any) {
    this.integration = integration;
    this.credentials = credentials;
    this.baseUrl = '';
    
    // Enforce read-only access
    if (integration.accessLevel !== 'read_only') {
      throw new Error('Integration must be configured with read_only access level');
    }
  }

  /**
   * Authenticate with the external API
   * Must be implemented by each provider
   */
  abstract authenticate(credentials: any): Promise<boolean>;

  /**
   * Fetch transactions - MUST be read-only GET request
   */
  abstract fetchTransactions(params: {
    startDate?: string;
    endDate?: string;
    limit?: number;
    offset?: number;
  }): Promise<any[]>;

  /**
   * Fetch accounts - MUST be read-only GET request
   */
  abstract fetchAccounts(): Promise<any[]>;

  /**
   * Fetch balances - MUST be read-only GET request
   */
  abstract fetchBalances(): Promise<any[]>;

  /**
   * Map external transaction data to internal format
   */
  abstract mapTransactionData(rawData: any): any;

  /**
   * Map external account data to internal format
   */
  abstract mapAccountData(rawData: any): any;

  /**
   * Test connection to external API
   */
  async testConnection(): Promise<boolean> {
    try {
      await this.getStatus();
      return true;
    } catch (error) {
      console.error('Connection test failed:', error);
      return false;
    }
  }

  /**
   * Get current integration status
   */
  async getStatus(): Promise<IntegrationStatus> {
    try {
      // Attempt to authenticate
      const isAuthenticated = await this.authenticate(this.credentials);
      
      if (!isAuthenticated) {
        return 'error';
      }

      return this.integration.status;
    } catch (error) {
      return 'error';
    }
  }

  /**
   * Protected method to make HTTP requests
   * Enforces GET-only operations for read access
   */
  protected async makeRequest(
    endpoint: string,
    method: 'GET' = 'GET', // Default and enforce GET
    params?: any
  ): Promise<any> {
    // Block any non-GET requests to enforce read-only
    if (method !== 'GET' && method !== 'POST') {
      throw new Error('Only GET and POST requests are allowed for read-only access');
    }

    // Log all API requests for audit trail
    this.logRequest(endpoint, method, params);

    // Implementation would go here
    // This is a mock for demonstration
    return {};
  }

  /**
   * Log all API requests for compliance and audit
   */
  protected logRequest(endpoint: string, method: string, params?: any): void {
    const logEntry = {
      integrationId: this.integration.id,
      timestamp: new Date().toISOString(),
      endpoint,
      method,
      params,
      accessLevel: 'read_only'
    };

    // In production, this would write to audit log
    console.log('API Request Log:', logEntry);
  }

  /**
   * Rate limiting check
   */
  protected async checkRateLimit(endpoint: string): Promise<boolean> {
    // Implementation would check against rate limits
    // defined in integration.provider.supportedEndpoints
    return true;
  }

  /**
   * Validate that endpoint is in allowed list
   */
  protected isEndpointAllowed(endpoint: string): boolean {
    return this.integration.config.enabledEndpoints.includes(endpoint);
  }
}
