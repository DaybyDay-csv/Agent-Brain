# Security and confidentiality

This public distribution contains templates, synthetic examples and a prototype runtime. Keep operational project records in a separate private repository.

## Handling sensitive information

- Never commit credentials, tokens, cookies, private prompts, personal data or real project logs.
- Verify repository visibility and the destination before synchronizing. Restrict access to private runtime state and keep it outside the checkout.
- Review outgoing changes and generated artifacts. Ignore rules and automated scans cannot guarantee that content is safe.
- Live provider, bridge and messaging integrations require separate configuration and review. Keep paid calls and delivery disabled until explicitly authorized.

## Reporting

Report a suspected vulnerability privately to the repository maintainer through GitHub. Avoid posting secrets in issues. If a credential was exposed, revoke or rotate it and review the repository history and affected artifacts.
