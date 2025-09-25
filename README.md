# Azure API Management LLM Policy Demo

This project demonstrates how to implement Quality of Service (QoS) based routing and rate limiting for Large Language Model (LLM) APIs using Azure API Management (APIM) policies. It showcases role-based access control, token-based rate limiting, and backend routing strategies for LLM workloads.

## Overview

The demo implements a tiered access system where clients with different Azure AD roles receive different levels of service when accessing LLM endpoints through APIM:

- **High QoS**: Premium users with specific roles get higher rate limits and priority backend routing
- **Low QoS**: Standard users get basic rate limits and standard backend routing

## Architecture

```
Client Application
       ↓ (Azure AD JWT Token)
Azure API Management
       ↓ (Policy Processing)
┌─────────────────┬─────────────────┐
│   High QoS      │    Low QoS      │
│ 1000 tokens/min │ 100 tokens/min  │
│ Priority Backend│ Standard Backend│
└─────────────────┴─────────────────┘
       ↓
Azure OpenAI Service
```

## Key Features

### 🔐 **Azure AD Token Validation**
- Validates JWT tokens against specific tenant and audience
- Extracts role claims and service principal information
- Secure authentication and authorization

### 🚀 **Role-Based QoS Routing**
- **High QoS**: Users with specific role IDs get premium treatment
  - 1000 tokens per minute per service principal
  - Priority backend with load balancing and circuit breakers
  - Enhanced metrics and monitoring
- **Low QoS**: Standard users get basic service
  - 100 tokens per minute globally shared
  - Standard backend with basic capacity

### 📊 **Token-Based Rate Limiting**
- Uses APIM's `llm-token-limit` policy for intelligent rate limiting
- Estimates prompt tokens for more accurate limiting
- Returns remaining token count in response headers
- Proper retry-after headers for rate limit exceeded scenarios

### 📈 **Comprehensive Metrics**
- Emits detailed metrics using `llm-emit-token-metric`
- Tracks QoS level, service principal, and API usage
- Configurable metric namespaces and dimensions

## Project Structure

```
├── main.py                 # Python demo client application
├── policy-example.xml      # APIM policy configuration (sanitized)
├── pyproject.toml         # Python project dependencies
├── uv.lock               # Lock file for dependencies
└── README.md             # This file
```

## Demo Client Application

The `main.py` file demonstrates:

- **Azure AD Authentication**: Uses `ClientSecretCredential` to obtain access tokens
- **JWT Token Analysis**: Decodes and displays token claims and roles
- **OpenAI Integration**: Makes multiple calls to test rate limiting behavior
- **Response Analysis**: Shows token usage, rate limiting headers, and timing

### Sample Output
```
--- Request 1 ---
Call start: 2025-09-25 14:30:15
Call end: 2025-09-25 14:30:18
HTTP/Code: 200
Headers/LLM Rate Limit remaining: 850
Headers/Retry-After: None
Usage/Prompt tokens: 25
Usage/Completion tokens: 125
Usage/Total tokens: 150
```

## APIM Policy Features

The `policy-example.xml` demonstrates:

### Inbound Processing
1. **Token Validation**: Validates Azure AD JWT tokens
2. **Role Extraction**: Determines QoS level based on role claims
3. **Service Principal Identification**: Extracts caller identity
4. **Conditional Routing**: Routes based on QoS determination

### Policy Components
- `validate-azure-ad-token`: Secure token validation
- `set-variable`: Dynamic QoS and identity extraction
- `choose/when`: Conditional policy application
- `llm-token-limit`: Intelligent rate limiting
- `llm-emit-token-metric`: Comprehensive metrics
- `set-backend-service`: Dynamic backend routing

## Environment Setup

### Required Environment Variables
```bash
AZURE_CLIENT_ID=your-service-principal-client-id
AZURE_CLIENT_SECRET=your-service-principal-secret
AZURE_TENANT_ID=your-azure-tenant-id
AZURE_OPENAI_ENDPOINT=https://your-apim-instance.azure-api.net/your-path/
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_TOKEN_SCOPE=your-api-scope
```

### Policy Placeholders
The policy file uses these placeholders that need to be replaced with actual values:

- `{{TENANT_ID}}` - Your Azure AD tenant identifier
- `{{AUDIENCE_URI}}` - Application audience URI for token validation
- `{{HIGH_QOS_ROLE_ID}}` - Role ID for premium access
- `{{METRICS_NAMESPACE}}` - Namespace for metrics collection
- `{{HIGH_QOS_BACKEND_ID}}` - Backend service for premium users
- `{{LOW_QOS_BACKEND_ID}}` - Backend service for standard users

## Getting Started

### Prerequisites
- Python 3.12+
- Azure subscription with APIM instance
- Azure OpenAI service
- Azure AD app registrations with appropriate roles

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd apim-llm-policy

# Install dependencies using uv (or pip)
uv sync
# OR
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your actual values
```

### Running the Demo
```bash
# Activate virtual environment
source .venv/bin/activate  # Linux/Mac
# OR
.venv\Scripts\activate.ps1  # Windows PowerShell

# Run the demo
python main.py
```

## Use Cases

This pattern is ideal for:

- **Enterprise LLM Gateways**: Providing tiered access to AI services
- **Cost Management**: Controlling LLM usage costs through rate limiting
- **SLA Compliance**: Ensuring different service levels for different user tiers
- **Multi-tenant Applications**: Isolating and controlling tenant access
- **API Monetization**: Implementing usage-based pricing models

## Security Considerations

- All sensitive values are externalized as placeholders
- JWT tokens are validated against specific tenants and audiences
- Service principal identities are tracked for audit purposes
- Rate limiting prevents abuse and controls costs
- Backend routing enables isolation and capacity management