# Free-First Resource Catalog

**Snapshot:** 2026-12-26  
**Purpose:** identify practical resources that can improve the FangedSpectre portfolio without adding unnecessary cost or privilege.

**Important:** these are candidates and references, not adopted dependencies. No software was installed by writing this catalog. Verify the current upstream license, release, maintenance status, platform terms, and exact cost before use.

## Core engineering baseline

| Need | Candidate | Upstream | Intended use | Adoption gate |
|---|---|---|---|---|
| Secret detection | Gitleaks | https://github.com/gitleaks/gitleaks | Scan working trees and Git history for accidentally committed credentials. | Use redacted reports; never copy discovered secret values into issues or chat. |
| Dependency vulnerabilities | OSV-Scanner | https://github.com/google/osv-scanner | Check supported manifests, lockfiles, and SBOMs against OSV data. | Pin version; keep lockfiles; review findings before automated upgrades. |
| Filesystem, IaC, and image scanning | Trivy | https://github.com/aquasecurity/trivy | Scan code repositories, configuration, dependencies, and container images. | Choose only scan modes relevant to the repo; record database freshness. |
| Static analysis | Semgrep Community Edition | https://github.com/semgrep/semgrep | Add language-aware security and correctness rules. | Verify the applicable edition/license and avoid sending private source to hosted services. |
| GitHub Actions review | actionlint | https://github.com/rhysd/actionlint | Lint workflow YAML and common Actions mistakes. | Run locally or in CI with read-only permissions. |
| GitHub Actions security review | zizmor | https://github.com/woodruffw/zizmor | Detect risky workflow patterns and supply-chain issues. | Review findings; pin third-party actions to immutable SHAs where practical. |
| Repository security posture | OpenSSF Scorecard | https://github.com/ossf/scorecard | Measure public repository supply-chain practices. | Treat score as a signal, not a security certification. |
| Web application testing | OWASP ZAP | https://github.com/zaproxy/zaproxy | Passive/authorized testing of a controlled staging target. | Only scan systems the owner has authorized; do not aim at unrelated public systems. |

## Testing and quality

| Need | Candidate | Upstream | Intended use | Adoption gate |
|---|---|---|---|---|
| Browser end-to-end tests | Playwright | https://github.com/microsoft/playwright | Verify complete browser journeys, including mobile viewports. | Keep tests deterministic; use synthetic accounts/data; no live payment capture. |
| JavaScript unit tests | Vitest | https://github.com/vitest-dev/vitest | Fast unit and component tests for Vite-based projects. | Match the existing framework; do not migrate a working test stack without cause. |
| Python tests | pytest | https://github.com/pytest-dev/pytest | Test Python packages, APIs, and deterministic worker behavior. | Use the standard library unittest where it already meets the need. |
| Accessibility checks | axe-core | https://github.com/dequelabs/axe-core | Detect common accessibility issues in web interfaces. | Combine automated checks with keyboard and screen-reader review. |
| Performance and accessibility audits | Lighthouse CI | https://github.com/GoogleChrome/lighthouse-ci | Track page performance, accessibility, and best-practice regressions. | Run against preview builds; define budgets before enforcing failures. |

## Data, documentation, and local-first foundations

| Need | Candidate | Upstream | Intended use | Adoption gate |
|---|---|---|---|---|
| Embedded relational storage | SQLite | https://sqlite.org | Local-first state, small services, and reproducible prototypes. | Define backups, migrations, access control, and encryption needs separately. |
| Analytical SQL | DuckDB | https://github.com/duckdb/duckdb | Local analytics over CSV, Parquet, and other supported data. | Use only with approved datasets; keep household/customer data segregated. |
| Documentation site | MkDocs | https://github.com/mkdocs/mkdocs | Generate versioned project documentation from Markdown. | Add only where a project benefits from a docs site; plain Markdown remains canonical. |
| Diagrams as text | Mermaid | https://github.com/mermaid-js/mermaid | Keep architecture and workflow diagrams reviewable in Git. | Keep a textual explanation and validate diagrams in CI when possible. |

## GitHub-native capabilities

- **GitHub Actions:** CI for tests, lint, and security scans. Check current plan quotas and repository visibility before relying on hosted minutes.
- **Dependabot:** dependency update and advisory workflows where available. Review each proposed update; never auto-merge sensitive payment or infrastructure changes.
- **CodeQL / GitHub code scanning:** useful for supported languages and repository types. Verify current plan eligibility, especially for private repositories, before treating it as a zero-cost control.
- **Branch protection / rulesets:** require review and checks where the account plan and repository permissions allow. This is a repository-administration change and is not enabled by this catalog.
- **GitHub secret scanning:** use only where available; it does not replace Gitleaks or careful secret-handling practices.

Official documentation:
- Actions: https://docs.github.com/actions
- Dependabot: https://docs.github.com/code-security/dependabot
- Code scanning: https://docs.github.com/code-security/code-scanning
- Rulesets: https://docs.github.com/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets

## Research and discovery channels already used

| Resource | What it can do | Boundary |
|---|---|---|
| Connected GitHub account (FangedSpectre) | Inventory repositories, inspect files/branches/PRs, and prepare authorized branch changes. | Account visibility is not permission to merge, deploy, or change repository administration. |
| Connected Firecrawl research | Search current developer documentation and public sources; scrape specified pages when needed. | Search credits/quotas may apply. Do not assume unlimited or zero-cost usage; do not make it a production dependency by default. |
| `awesome-selfhosted` repository in the portfolio | Discover self-hosted software candidates. | A directory is not due diligence; verify license, maintenance, security, hardware, and operational cost. |
| `the-book-of-secret-knowledge` repository in the portfolio | Discover technical references and learning material. | Verify source quality, relevance, and license before adopting or redistributing material. |

## Adoption checklist

Before adding any tool to a repository:

1. Name the specific gap it closes and the repository that owns the gap.
2. Confirm upstream source, current release, license, maintenance, and security history.
3. Confirm the tool can run within the **$0** constraint without a credit card, paid API, or mandatory hosted plan.
4. Identify what data leaves the machine and what permissions the tool receives.
5. Pin versions and add a reproducible test or workflow.
6. Document upgrade, failure, and removal paths.
7. Add it to the dependency record only after it is actually adopted and verified.

## Portfolio-wide rule

Prefer a small shared baseline over installing every scanner everywhere. Start with the tools that match each repository's language and risk: secret scan, dependency scan, workflow lint, relevant unit tests, and a browser/accessibility check for user-facing apps. Add container, dynamic, or infrastructure scans only where the repository actually has those surfaces.

No tool in this catalog authorizes a production deployment, credential change, payment activation, or external scan.
