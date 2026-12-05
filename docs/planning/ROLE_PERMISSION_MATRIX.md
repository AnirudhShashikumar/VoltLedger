# Role and permission matrix

The application authorizes every request on the server, including direct API and download calls. Consumer ownership comes from the authenticated account's linked consumer. An object identifier supplied by a client cannot grant scope. Administrator actions require an active administrator account. See the [business rules](BUSINESS_RULES.md) for status and validation and the [data lifecycle policy](../database/DATA_LIFECYCLE_POLICY.md) for permitted deletion.

| Operation | Guest or invited user | Administrator | Consumer |
| --- | --- | --- | --- |
| Sign in | Request sign-in; active credentials required | Own active account | Own active account |
| Consumer enrollment | Redeem valid, unused, unexpired invitation for its bound consumer | Provision invitation, invalidate unused invitation, disable or reactivate consumer login | Own enrollment through invitation only |
| Session/password | None without a valid login except invitation acceptance | Own logout and password change | Own logout and password change |
| Consumer profile | None | Create, view, search, edit approved operational/contact fields, deactivate when eligible or delete unused profiles | View own profile; update own display name and phone while operationally active |
| Meters and readings | None | Register, activate, retire/replace, record and correct readings, delete eligible draft or unbilled data | Read own meter and consumption history, including retired meters |
| Tariffs | None | Create/edit/delete eligible drafts and publish; read all versions | Read the applied version and slab details on own bills |
| Bills | None | Issue eligible bills and view or download issued bills; no edit or deletion | Read or download own issued bill |
| Payments | None | Post simulated payment on any valid bill and view or download its receipt; no edit or deletion | Post simulated payment on own bill and view or download own receipt; no edit or deletion |
| Complaints | None | Create for any active consumer, read/manage all, start, resolve, reopen or close | Create for self while operationally active; read own, reopen own RESOLVED complaint; no direct content edit or deletion |
| Audit | None | Read permitted administrative audit entries | None; see consumer-visible complaint history and own receipts |
| Reports and search | None | Operational search and reports/filters across consumers | Own dashboard, supported history filters and scoped downloads only |
| Runtime identity or administrator creation | None | No management interface for database identities or creation of administrators | None |

## Enrollment, credentials and session rules

- Bootstrap administrator identities outside public enrollment via authorized setup. No consumer can assign a role. An administrator creates a consumer profile and may issue an invitation tied to that profile and intended login identifier. Use an unpredictable token, store its verifier, and deliver the token through the approved local demonstration channel. It expires after 24 hours and becomes unusable after successful redemption or explicit revocation. Reissue revokes any prior pending token for the profile.
- Registration is the invited consumer setting a password and activating the bound account in one operation. The redemption request cannot override the profile, login identity or role bound to the token. Permit only one enrolled account per profile in the initial release and a unique normalized login email across accounts. An administrator cannot view or set the consumer's actual password. Login email is fixed after enrollment in this release. Operational contact and login identity serve distinct purposes.
- Require passwords of 12–128 characters and store a salted adaptive password hash using a vetted implementation to be chosen at M7. Allow password managers and spaces. Do not truncate input. Require the current password for an authenticated change; revoke active sessions after a change and require sign-in again. Public recovery and email delivery are outside scope. If recovery is needed in the demonstration, use authorized environment reset with synthetic accounts.
- Use an expiring and revocable server-side session, with 30 minutes idle time and 8 hours absolute duration. At the boundary the session is invalid. Use HTTP-only same-site cookies, CSRF protection for state changes and a secure cookie in HTTPS deployments. For a local loopback HTTP demonstration, document the environment-specific cookie transport behavior without changing authorization checks. Disablement immediately revokes sessions. Reactivation requires a fresh sign-in. Rate-limit authentication attempts by the server with a verified M7 configuration and generic external responses.
- An enabled account for an operationally inactive consumer retains scoped historical reads and permitted existing-complaint reopening. Account disablement is a separate access-control decision. The application never sends database credentials to the browser and the final application account is non-root.
