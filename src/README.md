# Regulatory Crypto Monitoring Platform

A comprehensive real-time monitoring, analysis, and insight generation platform for cryptocurrency exchanges, brokers, custodians, and blockchain transactions. Built with React, TypeScript, and a focus on regulatory compliance.

![Platform Version](https://img.shields.io/badge/version-2.0.0-blue)
![React](https://img.shields.io/badge/React-18+-blue)
![TypeScript](https://img.shields.io/badge/TypeScript-5+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 🚀 Features

### Core Functionality
- **📊 Real-time Dashboard** - Live widgets showing alerts, cases, transactions, and system health
- **🚨 Alerts Center** - Advanced filtering, sorting, and alert management
- **📁 Case Management** - Investigation workflow with status tracking
- **🏢 Institution Portal** - Monitor integrated crypto institutions
- **🔌 API Integrations** - Read-only connections to exchanges, custodians, and blockchain nodes
- **💱 Transaction Explorer** - Advanced transaction search and risk scoring
- **📈 Analytics** - Comprehensive data visualization and reporting
- **⚖️ Rules Engine** - Configurable compliance rules with real-time alerting
- **👥 User Management** - Role-based access control (Operator, Investigator, Admin, Institution)
- **🔍 System Monitoring** - Service health tracking and performance metrics

### Security Features
- **🔐 Read-Only API Access** - All external integrations enforce read-only permissions
- **🔒 Encrypted Credentials** - AES-256 encryption for all API keys
- **📝 Complete Audit Trail** - Every action logged for compliance
- **🛡️ Multi-Factor Authentication** - Enhanced security for user access
- **🌐 IP Whitelisting** - Network-level security controls
- **📊 Rate Limiting** - Protection against API abuse

## 🏗️ Architecture

### Read-Only Integration System

The platform connects to external crypto institutions (exchanges, custodians, brokers) with **strictly read-only access**:

```
Institution API → Authentication → Read-Only Validation → Data Retrieval
    ↓                                                           ↓
Data Transformation ← Platform Database ← Audit Logging
    ↓
Analytics & Compliance Monitoring
```

**What the platform CAN do:**
✅ Retrieve account balances
✅ Fetch transaction history  
✅ Read user information
✅ Monitor trades and transfers
✅ Access blockchain data

**What the platform CANNOT do:**
❌ Execute trades or orders
❌ Transfer or withdraw funds
❌ Modify user accounts
❌ Change security settings
❌ Delete data on external systems
❌ Access private keys

### Supported Integration Providers

| Provider | Type | Status |
|----------|------|--------|
| Coinbase Pro | Exchange | ✅ Implemented |
| Binance | Exchange | 🔄 Ready |
| Kraken | Exchange | 🔄 Ready |
| Fireblocks | Custodian | 🔄 Ready |
| Anchorage Digital | Custodian | 🔄 Ready |
| Circle (USDC) | Payment Processor | 🔄 Ready |
| Ethereum Node | Blockchain | 🔄 Ready |

## 🛠️ Tech Stack

- **Frontend Framework:** React 18+ with TypeScript
- **Routing:** React Router v6
- **UI Components:** shadcn/ui (Radix UI primitives)
- **Styling:** Tailwind CSS v4.0
- **Charts:** Recharts
- **Icons:** Lucide React
- **State Management:** React Context API
- **Real-time Updates:** WebSocket (mock implementation)
- **Build Tool:** Vite

## 📦 Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd regulatory-crypto-monitoring

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# API Configuration
VITE_API_BASE_URL=https://api.regmonitor.com
VITE_WS_URL=wss://ws.regmonitor.com

# Feature Flags
VITE_ENABLE_DARK_MODE=true
VITE_ENABLE_MFA=true

# Integration Settings
VITE_INTEGRATION_SYNC_INTERVAL=15 # minutes
```

### Theme Configuration

The platform supports light and dark modes with customizable color schemes. Edit `/styles/globals.css` to modify:

- Primary color: `#0052CC` (blue)
- Secondary color: `#172B4D` (dark blue)
- Success: `#36B37E` (green)
- Warning: `#FFAB00` (yellow)
- Error: `#FF5630` (red)

## 👥 User Roles

### Operator
- View dashboard and alerts
- Manage day-to-day monitoring
- Create basic reports

### Investigator
- All Operator permissions
- Create and manage cases
- Advanced analytics access
- Transaction deep-dive

### Admin
- All Investigator permissions
- User management
- System configuration
- Integration management
- Rules engine administration

### Institution
- Limited portal access
- View own institution data
- Submit compliance reports
- Integration status monitoring

## 📖 Documentation

Comprehensive guides available in `/guidelines/`:

- **[API Integration Architecture](guidelines/API_Integration_Architecture.md)** - Technical architecture for read-only integrations
- **[Institution Integration Guide](guidelines/Institution_Integration_Guide.md)** - Step-by-step setup for institutions
- **[Development Guidelines](guidelines/Guidelines.md)** - Development best practices

## 🔐 Security

### Authentication
- JWT-based authentication
- Session management
- Multi-factor authentication support
- Automatic session timeout

### Data Protection
- All API credentials encrypted at rest (AES-256)
- TLS 1.3 for data in transit
- No plaintext storage of sensitive data
- Regular security audits

### Compliance
- SOC 2 Type II ready architecture
- GDPR compliant data handling
- Audit trail for all operations
- Data retention policies

## 🧪 Testing

```bash
# Run tests
npm test

# Run tests with coverage
npm run test:coverage

# Run E2E tests
npm run test:e2e
```

## 📱 Responsive Design

The platform is fully responsive and optimized for:
- **Desktop:** 1920px+ (primary use case)
- **Laptop:** 1366px - 1920px
- **Tablet:** 768px - 1366px
- **Mobile:** 320px - 768px

Mobile features:
- Hamburger menu navigation
- Collapsible sidebar drawer
- Touch-optimized interactions
- Responsive tables and charts

## 🚀 Deployment

### Docker Deployment

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

```bash
# Build Docker image
docker build -t regmonitor:latest .

# Run container
docker run -p 3000:3000 regmonitor:latest
```

### Cloud Deployment

The platform can be deployed to:
- **AWS:** S3 + CloudFront (static), ECS (containerized)
- **Vercel:** Direct deployment from GitHub
- **Netlify:** Continuous deployment
- **Azure:** Static Web Apps or App Service

## 🔄 API Integration Setup

### For Institutions

1. Navigate to **Integrations** page
2. Click **Add Integration**
3. Select your platform type (Exchange, Custodian, etc.)
4. Enter read-only API credentials
5. Configure sync intervals
6. Test connection
7. Activate integration

### Example: Coinbase Pro Integration

```typescript
// Read-only API configuration
{
  apiKey: "your-api-key",
  apiSecret: "your-api-secret",
  passphrase: "your-passphrase",
  permissions: ["view"] // Read-only
}
```

See [Institution Integration Guide](guidelines/Institution_Integration_Guide.md) for detailed setup instructions.

## 📊 Data Flow

```
External APIs → Integration Adapters → Data Transformation
                                             ↓
    UI Components ← State Management ← Platform Database
                                             ↓
                                      Audit Logging
```

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow TypeScript best practices
- Write meaningful commit messages
- Add tests for new features
- Update documentation
- Ensure mobile responsiveness
- Follow the existing code style

## 📝 Changelog

### Version 2.0.0 (Current)
- ✨ **New:** API Integration System with 7 supported providers
- ✨ **New:** Read-only integration architecture
- ✨ **New:** Integration management UI with 3 tabs
- ✨ **New:** Visual architecture diagram component
- 🔒 **Security:** Enforced read-only access at multiple layers
- 📚 **Docs:** Comprehensive integration guides
- 🎨 **UI:** Enhanced mobile responsiveness
- 🐛 **Fix:** Accessibility warnings in Sheet component
- 🐛 **Fix:** JSX structure in AlertsPage

### Version 1.0.0
- 🎉 Initial release
- 📊 Dashboard with live widgets
- 🚨 Alerts center
- 📁 Case management
- 🏢 Institution portal
- 💱 Transaction explorer
- 📈 Analytics page
- ⚖️ Rules engine
- 👥 User management
- 🔍 System health monitoring

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation:** [/guidelines](guidelines/)
- **Issues:** [GitHub Issues](your-repo-url/issues)
- **Email:** support@regmonitor.com
- **Emergency:** Available 24/7 through platform

## 🙏 Acknowledgments

- Built with [React](https://react.dev/)
- UI components from [shadcn/ui](https://ui.shadcn.com/)
- Icons by [Lucide](https://lucide.dev/)
- Charts by [Recharts](https://recharts.org/)
- Styled with [Tailwind CSS](https://tailwindcss.com/)

## 🗺️ Roadmap

### Q1 2025
- [ ] Implement remaining provider adapters (Binance, Kraken, etc.)
- [ ] Add webhook support for real-time events
- [ ] Enhanced analytics with ML-powered insights
- [ ] Mobile native apps (iOS/Android)

### Q2 2025
- [ ] GraphQL API support
- [ ] Advanced rule builder with visual interface
- [ ] Multi-tenancy support
- [ ] White-label deployment options

### Q3 2025
- [ ] AI-powered anomaly detection
- [ ] Automated compliance reporting
- [ ] Integration with regulatory reporting systems
- [ ] Advanced forensic tools

---

**Built with ❤️ for regulatory compliance and crypto security**
