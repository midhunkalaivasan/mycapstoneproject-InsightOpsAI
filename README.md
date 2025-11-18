# 🔍 InsightOps AI - Observability Agent

> An intelligent multi-agent system powered by Google ADK for comprehensive Grafana observability analysis with automatic summarization and GitHub integration.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4)](https://cloud.google.com/adk)
[![MCP](https://img.shields.io/badge/MCP-Compatible-green)](https://modelcontextprotocol.io/)

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Use Cases](#use-cases)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

The **Observability Agent** is an advanced AI-powered assistant designed to revolutionize how teams interact with their observability infrastructure. Built on Google's Agent Development Kit (ADK), it combines the power of large language models with specialized tools to provide intelligent insights into Grafana dashboards, alerts, and metrics.

### What Makes It Special?

- **🤖 Multi-Agent Architecture**: Primary agent for data retrieval + secondary agent for intelligent summarization
- **📊 Grafana Integration**: Full access to dashboards, alerts, datasources, and more via MCP
- **🔧 GitHub Integration**: Search repositories, find sample projects, and discover best practices
- **⚡ Parallel Processing**: Automatic summarization runs concurrently with main queries
- **💬 Natural Language Interface**: Ask questions in plain English, get structured answers
- **📝 Session Management**: Maintains context across conversations for coherent interactions

---

## 🏗️ Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         User Interface Layer                         │
│                     (Interactive CLI / Future UI)                    │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Google ADK Framework                            │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                   Session Management                         │   │
│  │  • InMemoryRunner (Main Agent)                              │   │
│  │  • InMemoryRunner (Summarizer Agent)                        │   │
│  │  • Session State Management                                 │   │
│  │  • Conversation History                                     │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    ▼                   ▼
    ┌───────────────────────┐ ┌───────────────────────┐
    │   Main Agent          │ │  Summarizer Agent     │
    │   (Gemini 2.5 Flash)  │ │  (Gemini 2.5 Flash)   │
    │                       │ │                       │
    │  Instruction:         │ │  Instruction:         │
    │  • Query GitHub       │ │  • Summarize response │
    │  • Query Grafana      │ │  • Extract key points │
    │  • Provide details    │ │  • Bullet format      │
    └───────┬───────────────┘ └───────────────────────┘
            │                           ▲
            │                           │
            │                  ┌────────┴────────┐
            │                  │  Response Text  │
            │                  │   Extraction    │
            │                  └─────────────────┘
            │
    ┌───────┴────────────────────────────┐
    │         Tool Layer (MCP)           │
    │  ┌──────────────┐ ┌──────────────┐│
    │  │ GitHub MCP   │ │ Grafana MCP  ││
    │  │  Toolset     │ │   Toolset    ││
    │  └──────┬───────┘ └──────┬───────┘│
    └─────────┼────────────────┼────────┘
              │                │
              ▼                ▼
┌─────────────────────┐ ┌────────────────────────┐
│  GitHub Copilot MCP │ │   Grafana MCP Server   │
│       (HTTP)        │ │      (Binary/Stdio)    │
│                     │ │                        │
│  • Search repos     │ │  • Dashboards CRUD     │
│  • Find samples     │ │  • Query datasources   │
│  • Code search      │ │  • Alert management    │
│  • Popular projects │ │  • Annotations         │
└─────────┬───────────┘ │  • Incidents           │
          │             │  • Prometheus/Loki     │
          ▼             │  • OnCall schedules    │
┌─────────────────────┐ └────────┬───────────────┘
│   GitHub API        │          │
│   (REST/GraphQL)    │          ▼
└─────────────────────┘ ┌────────────────────────┐
                        │   Grafana Instance     │
                        │   (Local/Cloud)        │
                        │                        │
                        │  • Dashboards          │
                        │  • Datasources         │
                        │  • Alerts & Rules      │
                        │  • Metrics & Logs      │
                        └────────────────────────┘

                    Data Flow Legend:
                    ═══════► Query Flow
                    -------► Response Flow
                    ······► Parallel Execution
```

### Component Breakdown

#### 1. **Agent Layer**

| Component | Model | Purpose | Tools |
|-----------|-------|---------|-------|
| Main Agent | Gemini 2.5 Flash Lite | Primary query handler | GitHub MCP, Grafana MCP |
| Summarizer Agent | Gemini 2.5 Flash Lite | Automatic summarization | None (LLM-only) |

#### 2. **MCP Integration Layer**

**GitHub MCP (HTTP Transport)**
- Connection: GitHub Copilot API
- Authentication: Bearer token
- Capabilities: Repository search, code exploration
- Mode: Read-only

**Grafana MCP (Stdio Transport)**
- Connection: Local binary execution
- Authentication: Service account token
- Capabilities: Full Grafana API access
- Mode: Read/Write

#### 3. **Session Management**

```
Session Architecture:
├── Main Agent Session (UUID-based)
│   ├── Conversation History
│   ├── Tool Call State
│   └── Context Window
└── Summarizer Agent Session (UUID-based)
    ├── Independent Context
    └── Ephemeral Summaries
```

---

## ✨ Features

### 🎯 Core Capabilities

#### Grafana Integration
- **Dashboard Management**
  - List and search dashboards
  - Get dashboard details and summaries
  - Create and update dashboards
  - Extract panel information
  - Generate dashboard deep links

- **Alerting & Monitoring**
  - View alert rules and their status
  - List contact points
  - Check OnCall schedules
  - Get current on-call users
  - Manage alert groups

- **Data Source Queries**
  - Query Prometheus metrics
  - Search Loki logs
  - List available datasources
  - Retrieve metadata (metrics, labels)

- **Incident Management**
  - List and search incidents
  - Create new incidents
  - Add activities to incidents
  - Post-mortem analysis support

- **Annotations**
  - Query annotations with filters
  - Create and update annotations
  - Tag management

#### GitHub Integration
- **Repository Discovery**
  - Search repositories by keywords
  - Find popular projects
  - Explore trending repos
  - Filter by language, stars, topics

- **Code Search**
  - Search code across repositories
  - Find implementation examples
  - Discover best practices
  - Reference sample projects

#### Multi-Agent Intelligence
- **Automatic Summarization**
  - Detects Grafana-related queries
  - Generates concise bullet-point summaries
  - Runs in parallel with main agent
  - Extracts key actionable insights

- **Context Awareness**
  - Maintains conversation history
  - Session-based state management
  - Understands follow-up questions

---

## 📦 Prerequisites

### System Requirements
- **Python**: 3.10 or higher
- **Operating System**: Windows, macOS, or Linux
- **Memory**: Minimum 4GB RAM recommended
- **Network**: Internet connection for API access

### Required Accounts & Tokens

1. **Google AI API Key**
   - Get from: [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Required for: Gemini model access

2. **GitHub Token** (Optional)
   - Get from: [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens)
   - Required for: GitHub MCP functionality
   - Scopes: `repo` (read access)

3. **Grafana Service Account Token**
   - Get from: Your Grafana instance > Administration > Service accounts
   - Required for: Grafana MCP functionality
   - Permissions: Minimum `Editor` role or custom RBAC permissions

### External Dependencies

1. **Grafana MCP Binary**
   - Download from: [grafana/mcp-grafana releases](https://github.com/grafana/mcp-grafana/releases)
   - Installation: Place in system PATH or specify full path
   - Supported platforms: Windows, macOS, Linux

---

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/observability-agent.git
cd observability-agent
```

### Step 2: Set Up Python Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**requirements.txt:**
```txt
google-genai-adk>=0.1.0
python-dotenv>=1.0.0
asyncio>=3.4.3
pydantic>=2.0.0
```

### Step 4: Install Grafana MCP Binary

**Windows:**
```powershell
# Download from releases page
Invoke-WebRequest -Uri "https://github.com/grafana/mcp-grafana/releases/latest/download/mcp-grafana-windows-amd64.exe" -OutFile "mcp-grafana.exe"

# Add to PATH or move to project directory
Move-Item mcp-grafana.exe C:\Windows\System32\
```

**macOS/Linux:**
```bash
# Download appropriate binary
curl -LO https://github.com/grafana/mcp-grafana/releases/latest/download/mcp-grafana-darwin-amd64

# Make executable
chmod +x mcp-grafana-darwin-amd64

# Move to PATH
sudo mv mcp-grafana-darwin-amd64 /usr/local/bin/mcp-grafana
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Required: Google AI API Key
GOOGLE_API_KEY=your_google_api_key_here

# Optional: GitHub Token
GITHUB_TOKEN=your_github_token_here

# Required: Grafana Configuration
GRAFANA_URL=http://localhost:3000
GRAFANA_SERVICE_ACCOUNT_TOKEN=your_grafana_service_account_token_here

# Optional: Grafana Organization (for multi-org setups)
# GRAFANA_ORG_ID=1
```

### Configuration Options

#### Grafana MCP Configuration

**Local Grafana Instance:**
```python
GRAFANA_URL=http://localhost:3000
```

**Grafana Cloud:**
```python
GRAFANA_URL=https://yourinstance.grafana.net
```

**Enable Debug Mode:**
Modify the code to add debug flag:
```python
StdioServerParameters(
    command="mcp-grafana",
    args=["-debug"],  # Enables detailed HTTP logging
    env={...}
)
```

**Custom Binary Path (Windows):**
```python
command="C:\\path\\to\\mcp-grafana.exe"
```

#### GitHub MCP Configuration

The GitHub MCP uses HTTP transport with the following defaults:
- URL: `https://api.githubcopilot.com/mcp/`
- Headers: Authorization (if token provided), X-MCP-Toolsets, X-MCP-Readonly
- Mode: Read-only

---

## 💻 Usage

### Starting the Agent

```bash
python interactive-m2.py
```

### Example Interactions

#### Example 1: Dashboard Analysis
```
You: Show me all my Grafana dashboards

🤔 Main Agent: .....
I found 15 dashboards in your Grafana instance:

1. **System Metrics** (UID: sys-metrics)
   - Panels: 12
   - Tags: infrastructure, linux
   - Last updated: 2 days ago

2. **Application Performance** (UID: app-perf)
   - Panels: 8
   - Tags: monitoring, apm
   - Last updated: 5 hours ago

[... more dashboards ...]

🔄 Generating summary....

📝 **Summary:**
• You have 15 dashboards across infrastructure and application monitoring
• Most active dashboards: System Metrics (updated 2 days ago) and Application Performance (5 hours ago)
• Common tags: infrastructure, monitoring, apm, kubernetes
• Recommendation: Consider consolidating dashboards with similar tags
```

#### Example 2: Alert Investigation
```
You: What alerts are currently firing?

🤔 Main Agent: .....
Currently, you have 3 firing alerts:

🔴 **High CPU Usage**
   - State: Firing for 15 minutes
   - Severity: Critical
   - Affected: production-server-01
   - Threshold: CPU > 90%

🟡 **Disk Space Low**
   - State: Firing for 2 hours
   - Severity: Warning
   - Affected: database-server-03
   - Threshold: Disk usage > 85%

[... more alerts ...]

🔄 Generating summary....

📝 **Summary:**
• 3 alerts firing: 1 critical, 2 warnings
• Critical issue: High CPU on production-server-01 (15 min)
• Action needed: Investigate CPU spike on prod server immediately
• Monitor: Disk space on database-server-03 approaching critical
```

#### Example 3: Post-Mortem Analysis
```
You: Show me incidents from last week

🤔 Main Agent: .....
Found 2 incidents from the past week:

📋 **Incident #1234: Database Connection Pool Exhaustion**
   - Occurred: 2024-11-15 14:30 UTC
   - Duration: 45 minutes
   - Severity: High
   - Status: Resolved
   - Root Cause: Connection leak in payment service
   - Actions: Deployed hotfix v2.3.1, increased pool size

📋 **Incident #1235: CDN Cache Miss Surge**
   - Occurred: 2024-11-16 09:15 UTC
   - Duration: 2 hours
   - Severity: Medium
   - Status: Resolved
   - Root Cause: Cache invalidation script error
   - Actions: Restored cache, updated deployment pipeline

🔄 Generating summary....

📝 **Summary:**
• 2 incidents last week, both resolved
• Main issue: Database connection pool exhaustion (45 min outage)
• Secondary issue: CDN performance degradation
• Preventive actions taken: Hotfix deployed, monitoring enhanced
• Follow-up: Review connection pooling strategy
```

#### Example 4: GitHub Integration
```
You: Find popular Grafana dashboard examples on GitHub

🤔 Main Agent: .....
Found several popular repositories with Grafana dashboard examples:

⭐ **grafana/grafana** (50k+ stars)
   - Official Grafana repository
   - Contains: Sample dashboards, provisioning examples
   - Language: TypeScript, Go

⭐ **prometheus/node_exporter** (15k+ stars)
   - Node Exporter dashboards
   - Contains: System monitoring dashboards
   - Language: Go

⭐ **grafana-dashboards/kubernetes** (3k+ stars)
   - Kubernetes monitoring dashboards
   - Contains: 20+ production-ready dashboards
   - Language: JSON

[... more repositories ...]
```

#### Example 5: Datasource Queries
```
You: Query Prometheus for CPU usage in the last hour

🤔 Main Agent: .....
Executing PromQL query: `rate(node_cpu_seconds_total[5m])`

📊 Results:
   - Time range: Last 1 hour
   - Data points: 720
   - Average CPU: 45.3%
   - Peak CPU: 89.2% at 14:23 UTC
   - Lowest CPU: 12.1% at 13:45 UTC

Graph data available for visualization.

🔄 Generating summary....

📝 **Summary:**
• CPU averaged 45.3% over the last hour
• Peak usage: 89.2% around 2:23 PM
• Relatively stable with one spike
• Current trend: Decreasing
```

### Command Reference

| Command | Description |
|---------|-------------|
| `exit` or `quit` | Exit the agent |
| `q` | Quick exit |
| Ctrl+C | Interrupt and exit |

---

## 🎯 Use Cases

### 1. Daily Operations
- **Morning standup prep**: "What incidents occurred overnight?"
- **System health check**: "Show me all firing alerts"
- **Dashboard review**: "List dashboards updated in the last 24 hours"

### 2. Incident Response
- **Quick triage**: "What are the top 5 alerts by severity?"
- **Root cause analysis**: "Show me logs from service X around 2 PM"
- **Impact assessment**: "Which dashboards are related to the payment service?"

### 3. Post-Mortem Analysis
- **Incident history**: "List all incidents from last month"
- **Pattern detection**: "Show me recurring alerts"
- **Timeline reconstruction**: "What happened between 2 PM and 4 PM yesterday?"

### 4. Dashboard Management
- **Discovery**: "Find dashboards tagged with 'kubernetes'"
- **Creation**: "Create a dashboard for monitoring Redis"
- **Optimization**: "Which dashboards have the most panels?"

### 5. Learning & Documentation
- **Best practices**: "Find Grafana dashboard examples on GitHub"
- **Reference implementations**: "Search for Prometheus alerting rules"
- **Sample projects**: "Show me popular monitoring setups"

### 6. Report Generation
- **Executive summary**: "Summarize system performance this week"
- **Team updates**: "What are the key metrics from production?"
- **Capacity planning**: "Show me resource usage trends"

---

## 📁 Project Structure

```
observability-agent/
├── interactive-m2.py              # Main application entry point
├── .env                           # Environment variables (not in git)
├── .env.example                   # Example environment configuration
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── docs/                          # Additional documentation
│   ├── architecture.md            # Detailed architecture docs
│   ├── api-reference.md           # API and tool reference
│   └── troubleshooting.md         # Extended troubleshooting guide
├── examples/                      # Usage examples
│   ├── grafana_queries.md         # Grafana query examples
│   └── github_integration.md      # GitHub integration examples
└── tests/                         # Test files (future)
    ├── test_agents.py
    └── test_mcp_tools.py
```

---

## 🔧 Troubleshooting

### Common Issues

#### Issue 1: "GOOGLE_API_KEY is not set"
**Solution:**
1. Ensure `.env` file exists in project root
2. Verify `GOOGLE_API_KEY=your_key` is set
3. Restart the application

#### Issue 2: "spawn mcp-grafana ENOENT"
**Solution:**
```python
# Use full path to binary
command="C:\\path\\to\\mcp-grafana.exe"  # Windows
command="/usr/local/bin/mcp-grafana"     # macOS/Linux
```

#### Issue 3: Grafana MCP Connection Failed
**Possible causes:**
- Grafana instance not running
- Incorrect service account token
- Network/firewall blocking connection

**Solution:**
1. Test Grafana access: `curl http://localhost:3000/api/health`
2. Verify token has correct permissions
3. Enable debug mode: `args=["-debug"]`

#### Issue 4: Rate Limit Errors
**Solution:**
- Wait a moment before retrying
- Consider using a different Gemini model
- Implement request throttling in code

#### Issue 5: GitHub MCP Not Working
**Solution:**
- Verify `GITHUB_TOKEN` is set
- Check token has `repo` read permissions
- Test token: `curl -H "Authorization: Bearer $GITHUB_TOKEN" https://api.github.com/user`

### Debug Mode

Enable detailed logging:

```python
# In the code, modify Grafana MCP creation:
StdioServerParameters(
    command="mcp-grafana",
    args=["-debug"],  # Add this line
    env={...}
)
```

### Logs Location

- **Application logs**: Console output
- **MCP logs**: Check stderr output
- **Grafana MCP logs**: Enabled with `-debug` flag

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### Areas for Contribution

1. **New Features**
   - Additional MCP server integrations
   - Custom tools development
   - UI/Web interface
   - Advanced summarization techniques

2. **Improvements**
   - Better error handling
   - Performance optimizations
   - Documentation enhancements
   - Test coverage

3. **Bug Fixes**
   - Report issues on GitHub
   - Submit pull requests with fixes

### Development Setup

```bash
# Fork and clone
git clone https://github.com/yourusername/observability-agent.git
cd observability-agent

# Create feature branch
git checkout -b feature/your-feature-name

# Make changes and test
python observability-agent.py

# Submit PR
git push origin feature/your-feature-name
```

---

## 📄 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Google ADK Team** - For the excellent Agent Development Kit
- **Grafana Labs** - For the MCP server implementation
- **Model Context Protocol** - For the standardized tool interface
- **Open Source Community** - For continuous inspiration

---

## 📞 Support & Contact

- **Issues**: [GitHub Issues](https://github.com/yourusername/observability-agent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/observability-agent/discussions)
- **Documentation**: [Wiki](https://github.com/yourusername/observability-agent/wiki)

---

## 🗺️ Roadmap

### Short Term (Q1 2025)
- [ ] Add more MCP integrations (Slack, PagerDuty)
- [ ] Implement long-term memory (Memory Bank)
- [ ] Add custom tool creation examples
- [ ] Web UI development

### Medium Term (Q2 2025)
- [ ] Sequential agent workflows
- [ ] Loop agents for monitoring
- [ ] Context compaction strategies
- [ ] Advanced observability features

### Long Term (Q3-Q4 2025)
- [ ] A2A Protocol support
- [ ] Agent evaluation framework
- [ ] Production deployment guides
- [ ] Enterprise features

---

**Built with ❤️ using Google ADK and MCP**

*Last updated: November 2024*