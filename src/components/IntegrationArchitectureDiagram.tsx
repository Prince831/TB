import { Card, CardContent, CardHeader, CardTitle, CardDescription } from './ui/card';
import { Shield, Lock, Eye, Database, RefreshCw, FileText, CheckCircle, AlertCircle } from 'lucide-react';

export function IntegrationArchitectureDiagram() {
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Read-Only Integration Architecture</CardTitle>
          <CardDescription>
            How the platform securely connects to institution APIs with read-only access
          </CardDescription>
        </CardHeader>
        <CardContent>
          {/* Data Flow Diagram */}
          <div className="space-y-6">
            {/* Step 1: Institution API */}
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
                <Shield className="h-6 w-6 text-blue-600 dark:text-blue-400" />
              </div>
              <div className="flex-1">
                <h3 className="mb-1">Institution API</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Exchange, broker, or custodian provides read-only API credentials
                </p>
                <div className="mt-2 p-3 bg-gray-100 dark:bg-gray-800 rounded-lg text-sm">
                  <p className="text-gray-700 dark:text-gray-300">
                    <strong>Examples:</strong> Coinbase Pro, Binance, Kraken, Fireblocks
                  </p>
                </div>
              </div>
            </div>

            {/* Arrow */}
            <div className="flex justify-center">
              <div className="w-1 h-8 bg-gradient-to-b from-blue-400 to-purple-400"></div>
            </div>

            {/* Step 2: Authentication & Validation */}
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-purple-100 dark:bg-purple-900/30 flex items-center justify-center">
                <Lock className="h-6 w-6 text-purple-600 dark:text-purple-400" />
              </div>
              <div className="flex-1">
                <h3 className="mb-1">Authentication & Validation</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Platform validates credentials and enforces read-only access
                </p>
                <div className="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-2">
                  <div className="p-2 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded text-xs">
                    <CheckCircle className="h-3 w-3 text-green-600 dark:text-green-400 inline mr-1" />
                    Encrypted credentials
                  </div>
                  <div className="p-2 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded text-xs">
                    <CheckCircle className="h-3 w-3 text-green-600 dark:text-green-400 inline mr-1" />
                    Read-only validation
                  </div>
                  <div className="p-2 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded text-xs">
                    <CheckCircle className="h-3 w-3 text-green-600 dark:text-green-400 inline mr-1" />
                    Rate limit checks
                  </div>
                  <div className="p-2 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded text-xs">
                    <CheckCircle className="h-3 w-3 text-green-600 dark:text-green-400 inline mr-1" />
                    Endpoint allow-list
                  </div>
                </div>
              </div>
            </div>

            {/* Arrow */}
            <div className="flex justify-center">
              <div className="w-1 h-8 bg-gradient-to-b from-purple-400 to-green-400"></div>
            </div>

            {/* Step 3: Data Retrieval */}
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center">
                <Eye className="h-6 w-6 text-green-600 dark:text-green-400" />
              </div>
              <div className="flex-1">
                <h3 className="mb-1">Read-Only Data Retrieval</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Platform fetches data using only GET requests
                </p>
                <div className="mt-2 p-3 bg-gray-100 dark:bg-gray-800 rounded-lg">
                  <p className="text-xs text-gray-700 dark:text-gray-300 mb-2">
                    <strong>Allowed Operations:</strong>
                  </p>
                  <ul className="text-xs text-gray-600 dark:text-gray-400 space-y-1 ml-4">
                    <li>• Retrieve account balances</li>
                    <li>• Fetch transaction history</li>
                    <li>• Get user information</li>
                    <li>• Query trade records</li>
                  </ul>
                  <p className="text-xs text-red-600 dark:text-red-400 mt-3">
                    <strong>Prohibited Operations:</strong> Trades, transfers, withdrawals, account modifications
                  </p>
                </div>
              </div>
            </div>

            {/* Arrow */}
            <div className="flex justify-center">
              <div className="w-1 h-8 bg-gradient-to-b from-green-400 to-yellow-400"></div>
            </div>

            {/* Step 4: Data Transformation */}
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-yellow-100 dark:bg-yellow-900/30 flex items-center justify-center">
                <RefreshCw className="h-6 w-6 text-yellow-600 dark:text-yellow-400" />
              </div>
              <div className="flex-1">
                <h3 className="mb-1">Data Transformation</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Convert provider-specific data to standardized platform format
                </p>
                <div className="mt-2 p-3 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg text-xs">
                  <p className="text-blue-900 dark:text-blue-100">
                    Each provider adapter maps external data structures to our internal schema, 
                    ensuring consistent analysis across all data sources.
                  </p>
                </div>
              </div>
            </div>

            {/* Arrow */}
            <div className="flex justify-center">
              <div className="w-1 h-8 bg-gradient-to-b from-yellow-400 to-indigo-400"></div>
            </div>

            {/* Step 5: Storage & Audit */}
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-indigo-100 dark:bg-indigo-900/30 flex items-center justify-center">
                <Database className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
              </div>
              <div className="flex-1">
                <h3 className="mb-1">Secure Storage & Audit Logging</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Data stored in platform database with complete audit trail
                </p>
                <div className="mt-2 p-3 bg-gray-100 dark:bg-gray-800 rounded-lg text-xs">
                  <p className="text-gray-700 dark:text-gray-300 mb-2">
                    <strong>Every API request is logged with:</strong>
                  </p>
                  <div className="grid grid-cols-2 gap-2 text-gray-600 dark:text-gray-400">
                    <div>• Timestamp</div>
                    <div>• User identity</div>
                    <div>• Endpoint accessed</div>
                    <div>• Response status</div>
                    <div>• IP address</div>
                    <div>• Records retrieved</div>
                  </div>
                </div>
              </div>
            </div>

            {/* Arrow */}
            <div className="flex justify-center">
              <div className="w-1 h-8 bg-gradient-to-b from-indigo-400 to-pink-400"></div>
            </div>

            {/* Step 6: Analytics */}
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-pink-100 dark:bg-pink-900/30 flex items-center justify-center">
                <FileText className="h-6 w-6 text-pink-600 dark:text-pink-400" />
              </div>
              <div className="flex-1">
                <h3 className="mb-1">Analytics & Compliance Monitoring</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Platform analyzes data for regulatory compliance and generates alerts
                </p>
                <div className="mt-2 grid grid-cols-1 sm:grid-cols-3 gap-2">
                  <div className="p-2 bg-pink-50 dark:bg-pink-900/20 border border-pink-200 dark:border-pink-800 rounded text-xs text-center">
                    <p className="text-pink-600 dark:text-pink-400">Transaction<br/>Monitoring</p>
                  </div>
                  <div className="p-2 bg-pink-50 dark:bg-pink-900/20 border border-pink-200 dark:border-pink-800 rounded text-xs text-center">
                    <p className="text-pink-600 dark:text-pink-400">Risk<br/>Assessment</p>
                  </div>
                  <div className="p-2 bg-pink-50 dark:bg-pink-900/20 border border-pink-200 dark:border-pink-800 rounded text-xs text-center">
                    <p className="text-pink-600 dark:text-pink-400">Alert<br/>Generation</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Security Guarantees */}
      <Card className="border-green-200 dark:border-green-800 bg-green-50 dark:bg-green-900/20">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Shield className="h-5 w-5 text-green-600 dark:text-green-400" />
            Security Guarantees
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex items-start gap-3">
              <CheckCircle className="h-5 w-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm">
                  <strong>No Write Operations:</strong> Platform cannot execute trades, 
                  transfers, or modify any data on your systems
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <CheckCircle className="h-5 w-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm">
                  <strong>Encrypted Credentials:</strong> All API keys stored with 
                  AES-256 encryption and never exposed in responses
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <CheckCircle className="h-5 w-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm">
                  <strong>Complete Audit Trail:</strong> Every API access logged for 
                  compliance and security review
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <CheckCircle className="h-5 w-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm">
                  <strong>Rate Limiting:</strong> Respects provider limits and prevents 
                  excessive API usage
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* What We Cannot Do */}
      <Card className="border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/20">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AlertCircle className="h-5 w-5 text-red-600 dark:text-red-400" />
            Platform Limitations (By Design)
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-gray-700 dark:text-gray-300 mb-3">
            The following operations are <strong>impossible</strong> for the platform to perform:
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            <div className="flex items-center gap-2 text-sm text-red-700 dark:text-red-300">
              <AlertCircle className="h-4 w-4" />
              Execute trades or orders
            </div>
            <div className="flex items-center gap-2 text-sm text-red-700 dark:text-red-300">
              <AlertCircle className="h-4 w-4" />
              Transfer or withdraw funds
            </div>
            <div className="flex items-center gap-2 text-sm text-red-700 dark:text-red-300">
              <AlertCircle className="h-4 w-4" />
              Modify user accounts
            </div>
            <div className="flex items-center gap-2 text-sm text-red-700 dark:text-red-300">
              <AlertCircle className="h-4 w-4" />
              Change security settings
            </div>
            <div className="flex items-center gap-2 text-sm text-red-700 dark:text-red-300">
              <AlertCircle className="h-4 w-4" />
              Delete data on your systems
            </div>
            <div className="flex items-center gap-2 text-sm text-red-700 dark:text-red-300">
              <AlertCircle className="h-4 w-4" />
              Access private keys or passwords
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
