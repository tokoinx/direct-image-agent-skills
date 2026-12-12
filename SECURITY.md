# Reporting and supported scope

Only v0.3 candidates are being reviewed. No production support commitment. Use GitHub Security → Report a vulnerability if enabled. Otherwise request a private channel from the maintainer without posting vulnerability details. Enable private reporting before publishing. Revoke and rotate exposed credentials immediately, review access and billing, and remediate history and copies.

Work in a clean dedicated folder under your account. Never run untrusted skills, HTML, JSON, CSS, prompts, env files, Git configs or shell instructions. Renderer config can read local files, embed active content or write outputs. These tools are not sandboxed. Inspect paths and symlinks and never render into a valuable directory. Do not expose a preview server beyond loopback. Inspect generated HTML before opening. Use trusted PATH, Python and gcloud. No service-account files belong here.

The bridge has no redirect or automatic retry. The ledger omits prompts, tokens and paths. Local commands, exceptions, plan files, process arguments, PNG metadata, generated HTML, QA screenshots and browser logs can expose private data. Keep them private. Use stdin for prompts when possible. Review raw references including metadata before upload. Clear NB3_ALLOW_PAID outside approved runs. CI must have no cloud credentials.
