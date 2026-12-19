# Changelog

## [0.13.0](https://github.com/fclairamb/solidping-python/compare/v0.12.0...v0.13.0) (2026-12-19)


### Features

* **api:** regenerate the SDK from SolidPing v0.72.0 (was v0.71.0): a check now reports when it was last disabled (`disabledAt`, omitted while it is enabled), and a failed raw result can carry a one-line cause of the failure (`failureReason`, requested with `with=failureReason` on the results endpoints) ([#39](https://github.com/fclairamb/solidping-python/issues/39)) ([941b31f](https://github.com/fclairamb/solidping-python/commit/941b31fa72c0c08ae307f60112cae44ad7ff4fef))

## [0.12.0](https://github.com/fclairamb/solidping-python/compare/v0.11.0...v0.12.0) (2026-12-18)


### Features

* **api:** regenerate the SDK from SolidPing v0.71.0 (was v0.70.0): check templates (save a check as a template with `saveCheckAsTemplate`, create one from it with `createCheckFromTemplate`, list and update its linked checks with `listTemplateLinkedChecks` and `propagateTemplate`, detach one with `detachTemplateLink`, set who can read it with `setTemplateVisibility`, download it as a file with `downloadTemplateDocument`, and read shared templates with `getSharedTemplate`, `listSharedTemplates` and `resolveTemplate`), propose the allowed hosts of a JS check script (`suggestJSAllowedHosts`), and hide a status page's recent updates timeline or past incidents section (`recentUpdates.hidden`, `pastIncidents.hidden`) ([#37](https://github.com/fclairamb/solidping-python/issues/37)) ([60a0608](https://github.com/fclairamb/solidping-python/commit/60a0608292f251a6741c08cb1e1b37b94271ef06))

## [0.11.0](https://github.com/fclairamb/solidping-python/compare/v0.10.0...v0.11.0) (2026-12-17)


### Features

* **api:** regenerate the SDK from SolidPing v0.70.0 (was v0.69.2): private regions for an organization (`listPrivateRegions`, `createPrivateRegion`, `updatePrivateRegion`, `deletePrivateRegion`), audit stream operations to test, retry and skip its backlog (`testAuditStream`, `retryAuditStream`, `skipAuditStream`, and the server-wide `listSystemAuditStreams`, `retrySystemAuditStream`), the Evidence API for audits (`getEvidenceIndex`, `getEvidenceInventory`, `getEvidenceIncidents`, `getEvidenceChanges`, `getEvidenceAvailability` with SLO attainment, `listEvidenceTokens`), member identity mappings per integration (`listIntegrationIdentities`, `syncIntegrationIdentities`, `setIntegrationIdentity`), resolving an AI agent's A2A Agent Card (`resolveA2AAgentCard`), the monitoring coverage report (`getMonitoringCoverage`) and the getting-started guide progress (`getOnboardingProgress`) ([#35](https://github.com/fclairamb/solidping-python/issues/35)) ([d6a0c61](https://github.com/fclairamb/solidping-python/commit/d6a0c611a77de571c67e0ccaec8c4fdbf0e07ad2))

## [0.10.0](https://github.com/fclairamb/solidping-python/compare/v0.9.0...v0.10.0) (2026-12-15)


### Features

* **api:** regenerate the SDK from SolidPing v0.69.2 (was v0.69.1): read and set an organization's default check regions (`getOrgDefaultRegions`, `setOrgDefaultRegions`, with the `inherited` regions from the system default), and read and set the system-wide region list and its default regions (`getSystemRegions`, `setSystemRegions`, `managedByEnv` when the server's environment pins them) ([#33](https://github.com/fclairamb/solidping-python/issues/33)) ([6d029a6](https://github.com/fclairamb/solidping-python/commit/6d029a652d897398d3712d339c51f42b9b110fb9))

## [0.9.0](https://github.com/fclairamb/solidping-python/compare/v0.8.0...v0.9.0) (2026-12-14)


### Features

* **api:** build and test the SDK against SolidPing v0.69.1 (was v0.69.0). The API is unchanged; the server now answers 400 `VALIDATION_ERROR` naming the field, instead of 500 `INTERNAL_ERROR`, when a check is created or updated with a malformed `period` or `regionSpread`, and a late agent result answers `CONFLICT` instead of `INTERNAL_ERROR` ([#31](https://github.com/fclairamb/solidping-python/issues/31)) ([8ff58a3](https://github.com/fclairamb/solidping-python/commit/8ff58a3199353f596da3f444b608629ac53165da))

## [0.8.0](https://github.com/fclairamb/solidping-python/compare/v0.7.0...v0.8.0) (2026-12-14)


### Features

* **api:** regenerate the SDK from SolidPing v0.69.0 (was v0.68.0): export the audit log as CSV or NDJSON (`exportEvents`), download a period's evidence pack (`getEvidencePack`), run and complete access reviews (`getAccessReview`, `completeAccessReview`), require two-factor authentication for an organization (`requireTwoFactor`, `membersWithoutTwoFactor`, `twoFactorEnrollmentRequired`), get the check dependency graph as a Mermaid flowchart (`format=mermaid`, optional `status` classes), read a status page's web app manifest (`statusPageManifest`) and set how often it refreshes (`refreshIntervalSeconds`), the new `mqtt-listen` check type (bulk delete reports `broker_in_use`, deleting an MQTT integration still in use returns 409), and the pt-BR and pt-PT locales ([#29](https://github.com/fclairamb/solidping-python/issues/29)) ([3d97958](https://github.com/fclairamb/solidping-python/commit/3d97958c9037106f9387ef80d6f37c16afee5866))

## [0.7.0](https://github.com/fclairamb/solidping-python/compare/v0.6.0...v0.7.0) (2026-12-12)


### Features

* **api:** regenerate the SDK from SolidPing v0.68.0 (was v0.67.1): delete your own account (`deleteMe`, GDPR erasure, the email retyped to confirm) and download your personal data as JSON (`exportMe`), and read the region verdicts of the last daily scheduling review without running one (`getLastSchedulingReview`, with an `adviceCode` per region) ([#27](https://github.com/fclairamb/solidping-python/issues/27)) ([335d63d](https://github.com/fclairamb/solidping-python/commit/335d63d579d13d6688014b67b75294ecd3e41d6b))

## [0.6.0](https://github.com/fclairamb/solidping-python/compare/v0.5.0...v0.6.0) (2026-12-10)


### Features

* **api:** regenerate the SDK from SolidPing v0.67.1 (was v0.66.0): planned maintenance can be left out of the availability (`availabilityExcludeMaintenance` in the organization settings, `excludeMaintenance` in the availability settings), and availability buckets report a `maintenance` status with `maintenanceChecks` and `maintenanceFailures` counts ([#25](https://github.com/fclairamb/solidping-python/issues/25)) ([d2ba7fd](https://github.com/fclairamb/solidping-python/commit/d2ba7fdb10cf84224c9f68ef81c30b4e35f71567))

## [0.5.0](https://github.com/fclairamb/solidping-python/compare/v0.4.0...v0.5.0) (2026-12-08)


### Features

* **api:** regenerate the SDK from SolidPing v0.66.0 (was v0.65.0): manage teams and their members, links and edit rights on check groups (`createTeam`, `listTeams`, `addTeamMember`, `setTeamLink`, `listCheckGroupTeams`…), nest check groups (`parentUid`), declare incidents that cover several checks or groups (`addIncidentTargets`, `removeIncidentTarget`), aggregate status page components by labels or picked checks (`selector`), preview a free check group slug (`suggestCheckGroupSlug`), and read the daily scheduling review (`getSchedulingReview`) ([#23](https://github.com/fclairamb/solidping-python/issues/23)) ([fa06b0d](https://github.com/fclairamb/solidping-python/commit/fa06b0d5e4272091f1cb112907516e6890ae7c10))

## [0.4.0](https://github.com/fclairamb/solidping-python/compare/v0.3.0...v0.4.0) (2026-12-06)


### Features

* **api:** regenerate the SDK from SolidPing v0.65.0 (was v0.64.0): read the state and exact payload of the anonymous usage ping (`getUsage`, super-admin only), hide a status page's visitor subscription widget (`settings.subscriptions.hidden`), and see when stored credentials are not encrypted (`credentialsEncryptionDisabled` on the current user, super admins only) ([#21](https://github.com/fclairamb/solidping-python/issues/21)) ([e8db976](https://github.com/fclairamb/solidping-python/commit/e8db976290f7b0ed78908357aab804094f120691))

## [0.3.0](https://github.com/fclairamb/solidping-python/compare/v0.2.0...v0.3.0) (2026-12-03)


### Features

* **api:** regenerate the SDK from SolidPing v0.64.0 (was v0.62.1): reset a check's history before a given date (`resetCheckHistory`, with a dry run), set a different impact on each component an incident affects, and give status page sections display settings (`settings.columns`, `settings.collapsedByDefault`) ([#19](https://github.com/fclairamb/solidping-python/issues/19)) ([dedea86](https://github.com/fclairamb/solidping-python/commit/dedea86b578152d3af363d5d08173fbcfa526ccc))

## [0.2.0](https://github.com/fclairamb/solidping-python/compare/v0.1.0...v0.2.0) (2026-12-03)


### Features

* **api:** regenerate the SDK from SolidPing v0.62.1 (was v0.59.0): declare incidents by hand and edit their postmortem (with an AI draft), add several checks to a status page section in one call, see a channel's last failed delivery, rotate an agent's sealing key and list sealing recipients, download agent releases, plus SOCKS5 proxies, maintenance windows tied to status pages and new incident fields (source, severity) ([#10](https://github.com/fclairamb/solidping-python/issues/10), [#13](https://github.com/fclairamb/solidping-python/issues/13), [#14](https://github.com/fclairamb/solidping-python/issues/14), [#17](https://github.com/fclairamb/solidping-python/issues/17)) ([8912d6d](https://github.com/fclairamb/solidping-python/commit/8912d6dfefd587b465e881c25fd369017e655e0c), [cc31411](https://github.com/fclairamb/solidping-python/commit/cc3141167edeb629b7ab0da9694f4db604700aaa), [ce2f5fa](https://github.com/fclairamb/solidping-python/commit/ce2f5fa7a52d6c65745223119106552be2758edb), [ce25a50](https://github.com/fclairamb/solidping-python/commit/ce25a50fd78a91cdda5be29e3de2e34efff2c044))

## 0.1.0 (2026-11-29)


### Features

* Python SDK generated from SolidPing's OpenAPI spec ([#5](https://github.com/fclairamb/solidping-python/issues/5)) ([3edf7c7](https://github.com/fclairamb/solidping-python/commit/3edf7c7584c83350ef5c4ac4dbda7466372fc552))
