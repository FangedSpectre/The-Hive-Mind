# Free and Open-Source Intake and Contribution Standard

This policy applies to new dependencies, tools, libraries, templates, and upstream pull requests across the FangedSpectre portfolio.

## The bar for adoption

A tool is a candidate only when:
- Its license is identified and compatible with the intended use.
- The repository has recent, credible maintenance activity or a documented reason to pin an older version.
- The project can be self-hosted or used on a genuinely free tier without a payment card or mandatory paid plan, unless Fang separately approves the cost.
- Its data handling, telemetry, authentication, and network behavior are understood.
- It solves a real portfolio problem better than existing code.

"Open source" and "free to run" are different claims. Model weights, datasets, hosted APIs, and commercial-use rights can have separate terms.

## Contribution priority

Prefer upstream pull requests that improve the project for everyone:
1. Reproducible bug fix with a failing test and a passing regression test.
2. Documentation correction with a verified example.
3. Accessibility, security, or privacy improvement supported by evidence.
4. Small compatibility or performance fix with benchmarks or tests.
5. A feature requested by maintainers or clearly within the project's roadmap.

Do not open speculative PRs, cosmetic drive-bys, generated noise, broad rewrites, or changes that only benefit a private downstream fork.

## Before opening an upstream PR

- Read CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, and license files.
- Check existing issues and PRs for duplicates.
- Reproduce the issue on a clean checkout and supported environment.
- Keep the patch narrow; include tests and update docs.
- Run the project's documented lint, typecheck, unit, integration, and build checks as applicable.
- Avoid unrelated formatting churn.
- Never include credentials, personal data, private project details, or copyrighted assets without permission.
- State exactly what was tested and what was not.

## Internal repository workflow

- Create a branch from the current default branch.
- Keep the PR focused on one repository and one outcome.
- Use draft status when tests or review are incomplete.
- Link relevant issues and evidence.
- Do not merge or deploy without explicit authorization where required.
- Close or supersede stale duplicate branches only after checking whether they contain unique work.

## Dependency record

Every adopted dependency should record:
- Name and canonical upstream URL.
- Exact version or commit.
- License and any model/data/asset terms.
- Why it is needed.
- Runtime, hosting, storage, and compute costs.
- Data sent to it and permissions it receives.
- Alternatives considered.
- Update and vulnerability-monitoring plan.

## Definition of done

A dependency is not "adopted" because it appears in package.json. A contribution is not "complete" because a PR exists. Completion requires reproducible validation, maintainer review where upstream, and an honest record of remaining risk.
