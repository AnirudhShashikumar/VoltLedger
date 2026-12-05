# Project status

**Date:** 6 December 2026  
**M0:** Documentation and context initialization complete.  
**Next gate:** Explicit authorization for M1, requirement analysis and business rules.

## Verified during M0

| Check | Observed result |
| --- | --- |
| Faculty references | Viewed the topic statement, requirements and assessment PNGs at their original paths. Extracted text and inspected rendered pages for all 34 physical pages of the report-format PDF, including the blank appendix continuation on p. 32. All named faculty references were accessible. |
| Existing Workbench evidence | Visually inspected the supplied local screenshot. It shows a successful 8.4.13 server query and a local authenticated session, port 3306, InnoDB and bind address 127.0.0.1 at capture time. |
| Read-only environment checks | Darwin ARM64, Node.js v24.14.1, npm 11.11.0, Git 2.54.0, Homebrew 7.0.19, Homebrew MySQL client 8.4.13, MySQL Workbench 26.10.0 and a running `mysqld` listener on 127.0.0.1:3306. The server query result is from the existing image. |
| Repository at entry | Git worktree on unborn `main`, with the ignore file and original references/evidence present. The database, documentation and script directories were already laid out, with no visible implementation files. |
| Repository during M0 | The worktree later showed local `main` and the local `origin/main` tracking ref at `a820421`. This appeared independently of M0 commands. M0 did not run a commit, push or fetch. A local tracking ref records local Git state. |
| Documentation checks | Checked all eleven requested files, 50 local Markdown links, 16 milestone sections, five rubric components with 19 traceability rows, 18 SQL plan entries and 43 planned test cases. `git diff --check` and a direct check of the Markdown files cover tracked and untracked content. An independent decimal calculation confirmed the ₹1,825 illustrative total. |
| Reference preservation | SHA-256 verification matched the five original files read at entry. No reference or environment evidence bytes changed. |

The initial brief also reports that `caching_sha2_password` is in use, password-validation policy is MEDIUM, anonymous users are removed, remote root is disabled and passwordless root access is rejected. Treat these as previously reported setup facts. M0 did not log in to MySQL, repeat authentication or privilege checks, or query live server variables. The brief and screenshot identify the server as Homebrew-based. The listener check verifies live process and address. A separate `brew list --versions` check was restricted by a Homebrew cache sandbox error, so it supplies no additional confirmation.

## M0 acceptance

- [x] Read the project brief and inspected all five named files.
- [x] Preserved original reference and evidence files.
- [x] Created all eleven requested planning and workspace Markdown files.
- [x] Extracted faculty obligations and optional items, rubric criteria and rating levels, and template instructions and inconsistencies.
- [x] Linked all rubric criteria to plans, evidence, demo steps and acceptance checks.
- [x] Reviewed Git ignore coverage and recorded follow-up proposals.
- [x] Stayed within documentation and read-only verification scope.
- [x] Stopped at the approval gate for M1.

## Proposed work and open issues

Application scaffolding, schema and migration scripts, runtime accounts, routines, seed data, tests, screens, benchmarks and academic marks remain pending. The [master plan](PROJECT_MASTER_PLAN.md) gives the verification and evidence gate for each milestone.

M1 should resolve the [business assumptions](DECISION_LOG.md#confirmation-queue), beginning with billing periods, tariff cutoffs, money precision, reading corrections, meter lifecycle, safe deletion and payment and complaint rules. Report release requires faculty confirmation of team details, template pagination and end-matter treatment. Implementation gates decide dependency versions and privilege evidence.

## Git ignore review

Existing rules protect `.env` and `.env.*`, with a deliberate exception for `.env.example`, and ignore private key patterns, log and test output, Next.js/dependency output, macOS clutter, `*.sql.gz` and `database/backups/`. The originals remain visible to Git. Sample checks used `git check-ignore -v -n --stdin`.

Proposed follow-up patterns are `.my.cnf`, `.mylogin.cnf`, `*.p12`, `*.pfx` and the agreed export locations or archive patterns for local private database dumps, for example `*.sql.zip`. A plain `database/dump.sql` currently falls through, so use `database/backups/` for private dumps or approve an exact path rule. Keep general `*.sql` visible for migrations, fixtures and query demonstrations. Maintain a placeholder-only environment example. If signed or personally identifying report artifacts are needed, keep them in an approved private submission location.

The ignore file was reviewed and is unchanged by M0.

## Original reference fingerprints

| Source | SHA-256 |
| --- | --- |
| [Problem statement](../references/problem-statement.png) | `581dbf021b6d38d9af9e0671c644cba5a656aebe3cdd06e8447bc7dc5553514e` |
| [Project requirements](../references/project-requirements.png) | `d93a536628f915e3998f6f572976ef19e8e6089dc416d6784b07f3c2d9049176` |
| [Assessment rubric](../references/assessment-rubric.png) | `55eceafd1d0c81eb6b322dc703add5bf80ca054f4f7c4129d4e29a69a59e7eac` |
| [Report format](../references/dbms-report-format.pdf) | `13585e1bb5824db03a2d22e3196290ba1633a91f11b48f81beef1f589936488f` |
| [Workbench evidence](../evidence/environment/mysql-workbench-verification.png) | `084b9d2cb7bb911ed26622c69441cd752d91769f364b5cc6c241c688af9528e1` |
