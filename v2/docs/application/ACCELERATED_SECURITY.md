# Local authentication and security review

## Identity choices

The accelerated release uses a local identity registry outside the project database. Keycloak with OIDC would give the team a mature identity provider and a path to MFA and recovery, with an additional service and offline setup dependency. A hosted provider adds internet dependence. A single-process local registry meets the classroom constraints and leaves the seven relational entities intact. [Prior architecture evaluation](AUTHENTICATION_DECISION.md)

- The private directory is owner-only. The identity file holds independently salted Node.js scrypt hashes with N=131,072, r=8, p=1. The CLI accepts the new password through stdin. File writes use a private temporary file, flush, atomic rename and a directory lock.
- The administrator matches an active consumer reference and issues a random single-use invitation with a 15-minute expiry. Only its hash is stored. At activation the server checks the owned reference and ID in MySQL, then consumes the invitation with the registry update. A verified consumer receives the code and username privately. Public activation requires the invitation.
- A new sign-in rotates the session. The token is random and opaque. A hash indexes the in-memory session, which expires after 30 idle minutes or eight hours. The cookie is host-only, HttpOnly and SameSite=Strict. It is Secure on an HTTPS origin. Sign-out revokes the current token. Registry changes and inactive/changed consumer bindings invalidate authenticated access.
- The app verifies the exact configured origin for form actions and API mutations. Username and global login counters limit attempts. Generic login failures prevent an account-existence distinction in the response.
- The application pool authenticates with exact admin or consumer runtime credentials. It compares account, UUID, version, socket, mode, schema and integrity session flags. Prepared SQL binds values. Dynamic structures come from fixed catalog and order names. SQL constraint and routine messages use an allowlist and safe fallback.
- Server-side role checks apply to pages, commands and HTTP routes. The app scopes each consumer’s reads and downloads by owner in SQL and derives complaint identity from the session. The consumer DB account can only call the complaint routine. It still has read access to its application schema for shared application repositories. End users receive only scoped application responses.
- The gateway uses loopback binding. HTTP supports the local classroom demo. Deployments would need HTTPS, shared session infrastructure, and a reviewed identity and operating model.

## Operations and residual limitations

Stop the server and restart to clear all sessions. Disable an account with `VOLTLEDGER_MODE=development node --conditions=react-server scripts/identity.ts disable <username>` from the app directory. Restore credentials through an operator-verified identity process. A disabled prior binding remains reserved. Credential reset and reissue require a local registry recovery decision and an owner-only backup. Preserve the consumer-to-reference mapping and revoke existing sessions before reopening the server. The registry is not an audit store, supports one process per profile and has no MFA, email delivery, or automated account recovery. A crash can leave a lock directory. Stop all writers and get operator confirmation before clearing a stale lock.

The four MySQL runtime secrets are in private ignored JSON profiles, validated by the local native client before saving. Configuration is passed to the application process as environment variables. No secret belongs in a shell command, Playwright artifact, academic evidence or Git. Installer accounts use separate mysql login paths and never participate in runtime.

[Status](ACCELERATED_STATUS.md) · [Isolation and authorization verification](evidence/final/MYSQL_INTEGRATION.json) · [Runtime grants](evidence/final/RUNTIME_PRIVILEGES.json) · [Production authentication](evidence/final/PUBLIC_AUTH_RUNTIME.json)
