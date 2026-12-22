<div align="center">

<a href="https://github.com/MohammedAhmedHosein/claudeforge">
  <img src="https://img.shields.io/badge/FEATURED-ClaudeForge-22D3EE?style=for-the-badge&labelColor=0A101F" alt="Featured: ClaudeForge" />
</a>

### 🛠️ [ClaudeForge](https://github.com/MohammedAhmedHosein/claudeforge): an engineering framework for Claude Code

**Safety guard, quality gates, least-privilege agents and a reviewed 3,800-skill library, installed with one command.**

<a href="https://github.com/MohammedAhmedHosein/claudeforge/releases/latest"><img src="https://img.shields.io/github/v/release/MohammedAhmedHosein/claudeforge?style=flat-square&color=10B981&labelColor=0A101F&label=release" alt="Latest release" /></a>
<img src="https://img.shields.io/badge/Go-single%20binary-22D3EE?style=flat-square&logo=go&logoColor=22D3EE&labelColor=0A101F" alt="Go" />
<img src="https://img.shields.io/badge/Claude%20Code-native%20plugin-A78BFA?style=flat-square&labelColor=0A101F" alt="Claude Code plugin" />
<img src="https://img.shields.io/badge/macOS%20%7C%20Linux%20%7C%20Windows-supported-94A3B8?style=flat-square&labelColor=0A101F" alt="Platforms" />
<img src="https://img.shields.io/badge/license-Apache--2.0-94A3B8?style=flat-square&labelColor=0A101F" alt="License" />

</div>

| | |
|---|---|
| 🛡️ **Guard** | Blocks force-pushes to `main`, home-folder wipes and secret uploads; asks before deploys and destructive SQL across 40+ tools (237 tested cases) |
| ✅ **Quality gates** | Runs a project's own build, lint and tests and refuses an unverified "production-ready" |
| 🤖 **Agents** | Ten specialists; the five reviewers are read-only, enforced by a hook, not a prompt |
| 📉 **Measured savings** | Test and log output cut by 99% on its benchmark corpus with every error kept; start-up cost measured and published |

```sh
# 🧩 as a Claude Code plugin
claude plugin install claudeforge --marketplace MohammedAhmedHosein/claudeforge

# ⚡ or the full install, with the guided setup and the live dashboard
curl -fsSL https://raw.githubusercontent.com/MohammedAhmedHosein/claudeforge/main/install/install.sh | sh
```
