# FangedSpectre Repository Atlas

**Inventory snapshot:** 2026-12-21  
**Scope:** 40 repositories visible through the connected FangedSpectre GitHub installation.  
**Purpose:** give every repository a job, prevent duplicate work, and direct free/open-source improvements to the right place.

> This is an operational map, not a claim that every repository is maintained, licensed, secure, or ready to ship. Roles are inferred from repository names, visible top-level structure, and existing project context. Confirm ownership, license, activity, and actual contents before making code changes.

## Portfolio map

### Studio, games, apps, and shared coordination

| Repository | Intended role | Next useful move |
|---|---|---|
| `Raven-Space` | Raven-led game experiments and prototypes | Keep each game isolated; finish test and playtest gates for THE QUARANTINE, WORLD EATER, and Last Light Courier. |
| `Nyx-Space` | Nyx-led app and product concepts | Turn concept PRs into small tested MVPs; preserve Nyx's authorship and separate voice. |
| `Spectre-Labs` | Studio identity, public site, shared tools | Maintain one canonical studio map, brand assets, security and site checks. |
| `Spectre-Labs-Games` | Game catalog and browser-game distribution | Verify every listed build, provenance, browser support, and offline behavior. |
| `Spectre-Labs-Apps` | Application portfolio and shared app infrastructure | Keep app inventory, security baseline, and reusable app templates current. |
| `The-Hive-Mind` | Shared coordination, agents, experiments, and portfolio index | Maintain this atlas, standards, and cross-project decisions. |
| `Specter-Labs-Films` | Film/video production workspace | Use project-specific folders, scripts, shot lists, asset manifests, and release records. |
| `MUSE` | Creative/product experiment; exact scope needs confirmation | Inspect README, license, and runtime before assigning a production role. |
| `FangedSpectre` | Account/profile repository | Keep profile README and links accurate; avoid using it as a general code dump. |

### AI systems, agents, and research

| Repository | Intended role | Next useful move |
|---|---|---|
| `raven-core` | Raven core runtime and operator infrastructure | Preserve security gates; test contracts, migrations, provenance, and failure behavior before deployment. |
| `Nyx` | Nyx platform, adapters, connectors, and prototypes | Maintain module boundaries, threat model, permission map, and staged integration tests. |
| `Project-AETHER` | AETHER research and agent architecture | Keep research reproducible; require threat-model and evaluation evidence for new capabilities. |
| `liminal-grid-heritage-relay` | Liminal Grid / Hive relay experiment | Document protocol, data boundaries, reproducible tests, and research status. |
| `liminal-grid-kaggle-experiment-001` | Liminal Grid Kaggle experiment | Convert loose `.txt` code artifacts into importable modules only after behavior is characterized and tested. |
| `Claude-Space` | Claude workspace and experiments | Consolidate existing workspace-structure PRs; define supported workflows and safe example configs. |
| `Evolution-` | Evolution workshop / small-business site experiments | Review existing starter PRs and choose one canonical baseline. |
| `The-Matrix-Code` | Experimental code / project shell | Confirm the intended product before adding runtime dependencies or deployment configuration. |

### Household Logistics and commerce

| Repository | Intended role | Next useful move |
|---|---|---|
| `householdlogistics.us` | Website and commerce implementation | Keep preview and production separate; payment activation remains gated on provider verification and end-to-end tests. |
| `HouseholdLogistics` | Business catalog, storefront notes, and product operations | Keep catalog data and storefront implementation clearly separated; document source of truth. |
| `Household-Logistics-Development-` | R&D and development workspace | Convert approved experiments into scoped proposals; avoid duplicating the production website repo. |
| `agent-commerce-analytics-template` | Commerce analytics app/template | Keep typed events, privacy-safe analytics, reproducible tests, and clear demo data. |
| `workflows-starter-template` | Reusable workflow/web app starter | Treat as a template; pin dependencies and document clean setup and deployment. |
| `eve-chat-template` | Chat/agent application template | Document architecture, environment variables, local setup, and adapter contracts. |
| `gumroad` | Large Gumroad-related codebase or mirror; exact relationship unverified | Treat as upstream/source material until fork status, license, and intended use are verified. Do not bulk-edit. |

### Reference libraries, upstream projects, and open-source source material

These repositories appear to be substantial public codebases, SDKs, curated lists, or reference projects. Their presence under this account does **not** prove they are forks, that their licenses permit every intended use, or that local changes should be made. Treat them as upstream/reference material until checked.

| Repository | Initial classification | Safe contribution path |
|---|---|---|
| `the-book-of-secret-knowledge` | Curated knowledge/reference list | Propose narrowly scoped fixes upstream only after checking contribution rules and source links. |
| `folly` | Large C++ library/source tree | Keep as upstream reference; contribute only a reproducible fix with tests and project-specific style compliance. |
| `stitch-skills` | Skills/tooling source | Verify origin, license, and compatibility before integrating skills. |
| `firecrawl` | Web crawling/search source project | Prefer documented integration or upstream issue/PR; never copy secrets or private data into examples. |
| `continue` | AI coding assistant source project | Evaluate integrations and extension points; avoid maintaining a private fork without a clear reason. |
| `awesome-selfhosted` | Curated self-hosted software list | Use as a discovery source; independently verify license, maintenance, and free-tier claims. |
| `AFFiNE` | Large collaborative workspace application | Evaluate as an optional platform; don't modify its core mirror for unrelated projects. |
| `Limitless-AI` | Large AI-related source tree; exact upstream status unverified | Audit origin, license, dependencies, and maintenance before reuse. |
| `VibeVoice` | Voice/audio model or tooling source | Check model and code licenses separately, hardware needs, and deployment cost. |
| `muse-gadget-sdk` | SDK source | Confirm API compatibility and license before adding it to MUSE. |
| `MetaGPT` | Agent framework source | Evaluate only in an isolated sandbox with pinned dependencies and bounded credentials. |
| `astryx` | Large source tree; role needs verification | Inspect metadata and license before assigning a product dependency. |
| `openvino` | Large inference/runtime source tree | Treat as upstream; use documented releases and supported integrations rather than custom forks. |
| `last30days-skill` | Research/search skill source | Verify data sources, terms, and reproducibility before use. |

## Operating rules

1. **No blind bulk edits.** A repository with a large upstream codebase is not an empty project shell.
2. **One purpose per repository.** If two repos overlap, document which one owns the canonical implementation.
3. **Branch before writing.** New work starts from the current default branch in a named feature branch.
4. **Pull request before merge.** Keep changes reviewable, scoped, and reversible.
5. **No duplicate PRs.** Inspect open PRs and branches before starting related work; improve an existing branch when appropriate.
6. **Free-first.** Prefer permissive, maintained, self-hostable tools with no mandatory paid service. Record unavoidable hosting, compute, storage, or API costs.
7. **License-first.** Public visibility is not a license. Verify code, asset, model-weight, and dataset licenses independently.
8. **Evidence over claims.** A test is passing only when a run or local result proves it. A project is live only when its live endpoint is checked.
9. **Secrets stay out of Git.** Use placeholders and secret managers; never commit API keys, tokens, customer data, or private exports.
10. **Production stays gated.** Draft PRs and candidate branches do not authorize deployment, payment activation, secret rotation, or changes to live customer data.

## Portfolio lifecycle

`DISCOVERED → CLASSIFIED → MAPPED → FOUNDATION → TESTED → REVIEWED → APPROVED → RELEASED`

A repository can remain at any stage. Do not skip a stage to make the dashboard look complete.

## Immediate priorities

1. Reconcile existing foundation/organization PRs across the studio repos; merge only after review and owner approval.
2. Finish and verify the playable builds in `Raven-Space` and the catalog in `Spectre-Labs-Games`.
3. Turn the best Nyx app concepts into independently tested MVPs in `Nyx-Space` / `Spectre-Labs-Apps`.
4. Keep `raven-core`, `Nyx`, and `Project-AETHER` behind explicit security and production gates.
5. Keep Household Logistics website, business catalog, and development work separated.
6. Create upstream contributions only where we have a concrete bug, test, documentation correction, or feature that benefits the upstream project itself.
