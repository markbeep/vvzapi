# Changelog

## [2.5.1](https://github.com/markbeep/vvzapi/compare/v2.5.0...v2.5.1) (2026-12-30)


### Bug Fixes

* **scraper:** remove relations a unit page no longer lists ([211d0a7](https://github.com/markbeep/vvzapi/commit/211d0a771ca230977f61a60f6d869ea6e8bd36e5))

## [2.5.0](https://github.com/markbeep/vvzapi/compare/v2.4.0...v2.5.0) (2026-12-27)


### Features

* **search:** ask what is incorrect when flagging a unit ([70285c0](https://github.com/markbeep/vvzapi/commit/70285c0e97975803741f02bc3b196c7807a0806a))
* **search:** make the filter search page the default ([d1c721b](https://github.com/markbeep/vvzapi/commit/d1c721bb092ebfd95f85dacb3443045f593c43c7))
* **search:** show a 404 page for missing pages ([e2236db](https://github.com/markbeep/vvzapi/commit/e2236db6f9de5ca31dfbd1a79d3aecc8f98f2f0d))


### Bug Fixes

* **search:** add noindex to /new page to prevent it from being indexed ([fa4a418](https://github.com/markbeep/vvzapi/commit/fa4a41838598d5191ffed9468acee43b847c92ef))

## [2.4.0](https://github.com/markbeep/vvzapi/compare/v2.3.0...v2.4.0) (2026-12-17)


### Features

* add dept alias for department ([63eb695](https://github.com/markbeep/vvzapi/commit/63eb695513f09020cc73570dc080281c19592ae9))
* add similar courses filter (similar:), tab on unit pages, and API endpoint ([034cfc0](https://github.com/markbeep/vvzapi/commit/034cfc068090666baf8b5aff0ed86eaf65974c05))
* compare semesters, e.g. s&gt;=2026S or semkez&lt;2025W ([ab792ec](https://github.com/markbeep/vvzapi/commit/ab792ecc052c2a68534ec71e99304934b8ad4df9))
* link to /new on failed section searches ([3650489](https://github.com/markbeep/vvzapi/commit/3650489a1809da8b5183d72f56a1a3c08c15c969))
* search course numbers typed as plain text ([ed79657](https://github.com/markbeep/vvzapi/commit/ed7965778f898028edea81f81dc294c162fde078))
* search plain words by meaning by default ([bde4c1e](https://github.com/markbeep/vvzapi/commit/bde4c1e1596d0e0868fcf87063336cbe7cf8a128))


### Bug Fixes

* count only explicit semantic: terms as semantic searches ([2922d60](https://github.com/markbeep/vvzapi/commit/2922d606ab176a43db52595219d69924ca79e0aa))
* let timed-out query embeddings finish in the background ([5d6437b](https://github.com/markbeep/vvzapi/commit/5d6437b214bd7b2236787b2fba2ebf420a6378f9))
* store course numbers uppercase ([6ec0084](https://github.com/markbeep/vvzapi/commit/6ec008486c8b55686de09f3ca216f9655d12b612))
* support negated number filter ([348ca3c](https://github.com/markbeep/vvzapi/commit/348ca3ce2b143778c9edd41ae2feb06b7406ec07))


### Performance Improvements

* remove search preloading while typing ([7771c42](https://github.com/markbeep/vvzapi/commit/7771c42bf5d0aa5bdd6df96d4ae8f7de161dffaf))


### Documentation

* describe semantic search as the default ([6cd8917](https://github.com/markbeep/vvzapi/commit/6cd8917c3b2cf7426a0e9c4a7b2045a7f2bd70f4))

## [2.3.0](https://github.com/markbeep/vvzapi/compare/v2.2.0...v2.3.0) (2026-12-16)


### Features

* add semantic search. Closes [#28](https://github.com/markbeep/vvzapi/issues/28) ([8b63702](https://github.com/markbeep/vvzapi/commit/8b63702b04c18e8dd5eb9c76f2f2a9c91a94e885))


### Bug Fixes

* correct unpublished and stale semester banners ([a42d7c9](https://github.com/markbeep/vvzapi/commit/a42d7c993e6c26cbe887af1eef87c6537002093d))
* **scraper:** do not crash on import when rescraping is enabled and the HTTP cache is empty ([8b63702](https://github.com/markbeep/vvzapi/commit/8b63702b04c18e8dd5eb9c76f2f2a9c91a94e885))
* **scraper:** fix latest_semkez spider not accessing the correct url ([79ae7c0](https://github.com/markbeep/vvzapi/commit/79ae7c07e2227df392c02efc767087b4d4abb805))


### Miscellaneous Chores

* move jinjax template checker from tests/ to scripts/ ([65b5dca](https://github.com/markbeep/vvzapi/commit/65b5dcaf40d716af8a5d6c7a9205ea89e3fa9983))


### Code Refactoring

* restructure files into feature-oriented structure ([09bfbb9](https://github.com/markbeep/vvzapi/commit/09bfbb91a371e115cf4a6440b6b5f6d452523d85))

## [2.2.0](https://github.com/markbeep/vvzapi/compare/v2.1.0...v2.2.0) (2026-11-17)


### Features

* **search:** add new preview search frontend with filters (under /new) ([5305ff5](https://github.com/markbeep/vvzapi/commit/5305ff5e750400a43389c2daf89a2034daf5a3c4))
* **search:** add order by "newest" ordering ([5305ff5](https://github.com/markbeep/vvzapi/commit/5305ff5e750400a43389c2daf89a2034daf5a3c4))


### Bug Fixes

* **search:** fix search results not being sorted by shown Title (asc) + Year (desc) correctly ([49c3020](https://github.com/markbeep/vvzapi/commit/49c302042cea8e51b7d51decb3b827afff166354))


### Code Refactoring

* **search:** remove compact results view from original search frontend ([5305ff5](https://github.com/markbeep/vvzapi/commit/5305ff5e750400a43389c2daf89a2034daf5a3c4))

## [2.1.0](https://github.com/markbeep/vvzapi/compare/v2.0.0...v2.1.0) (2026-11-15)


### Features

* **api:** add depth alias to section list ([fd60fe1](https://github.com/markbeep/vvzapi/commit/fd60fe1e571fdfc06110aa768f254fe1101f7a87))
* **api:** add direct section filter to unit sections ([e306db2](https://github.com/markbeep/vvzapi/commit/e306db2751a73a385a89833f1042d7e7d76aceae))
* **search:** support semkez filter ([aa07b47](https://github.com/markbeep/vvzapi/commit/aa07b4775fec027e4ae443cbc5cbec3a9b1a8539))


### Bug Fixes

* **api:** correct misc metrics counts ([43441b1](https://github.com/markbeep/vvzapi/commit/43441b18f96e76b812aa69ee3fb9447bbd11842c))
* **api:** deduplicate unit and section results ([3636ece](https://github.com/markbeep/vvzapi/commit/3636ece47b3a718e411d484ba4ffbe1b7dbe35eb))
* **api:** filter units by exact department ([05e536d](https://github.com/markbeep/vvzapi/commit/05e536d1296ba0e39a8fc28979c25454514c15fa))
* **api:** filter units by lecturer first name ([e3d2edc](https://github.com/markbeep/vvzapi/commit/e3d2edc9c6ea6c5f5c19e28dbc803edaba57b918))
* **api:** search unit titles in both languages ([570e7fb](https://github.com/markbeep/vvzapi/commit/570e7fbd8064fa6c1d4db5cf8b448be5b2e888b6))
* **search:** make order_by year sort by year ([5c0e05c](https://github.com/markbeep/vvzapi/commit/5c0e05c226612987090939db718193e54a85d3c3))
* **search:** reject invalid filter values ([51cc754](https://github.com/markbeep/vvzapi/commit/51cc754318bd38042a5b2be5a7dc4f863c145498))
* **search:** reject unknown filter keys ([b115669](https://github.com/markbeep/vvzapi/commit/b115669c63eed1e6c1cd02d57b790c41be901256))
* **search:** render query errors in frontend ([0f8dc02](https://github.com/markbeep/vvzapi/commit/0f8dc02560b24d83f2a40a906e5f9b21af44e493))
* **search:** sort full search units newest first ([6115af5](https://github.com/markbeep/vvzapi/commit/6115af5fbae086aee787a6858c4bbf45d9eac9e3))


### Dependencies

* update dependencies ([22097d0](https://github.com/markbeep/vvzapi/commit/22097d006865cce544317fcc8b1d592f5a67f8ef))
* update ruff typing changes ([22097d0](https://github.com/markbeep/vvzapi/commit/22097d006865cce544317fcc8b1d592f5a67f8ef))


### Documentation

* document API quirks and parameters ([e880979](https://github.com/markbeep/vvzapi/commit/e88097972b8ef8780bdfc0bcaafe4cd73fc692bd))


### Styles

* **search:** reformat templates with djlint ([22097d0](https://github.com/markbeep/vvzapi/commit/22097d006865cce544317fcc8b1d592f5a67f8ef))


### Code Refactoring

* **api:** mark 404 responses non-nullable ([30ac25d](https://github.com/markbeep/vvzapi/commit/30ac25d7266af751ca5fd3460138a964df34c326))
* **api:** mark unit lookup non-nullable ([b566024](https://github.com/markbeep/vvzapi/commit/b5660247add43cabfe2fcb3d5eae8788bb750034))

## [2.0.0](https://github.com/markbeep/vvzapi/compare/v1.13.3...v2.0.0) (2026-10-23)


### ⚠ BREAKING CHANGES

* **api:** move the data dump to /api/v1
* **api:** remove the deprecated /api/v2 mount

### Features

* **mcp:** use the compact search view ([7067b51](https://github.com/markbeep/vvzapi/commit/7067b51bae977d081e6e5d6d55e62fd3f83aead4))
* **search:** add compact/numbers/ids result views ([8705fcc](https://github.com/markbeep/vvzapi/commit/8705fcc7324fca74bd6aa095b15714157819683d))


### Documentation

* clarify how the project and API versions are handled ([c361ba1](https://github.com/markbeep/vvzapi/commit/c361ba1f2be98b6d99c45644053e9b7b8a821260))


### Code Refactoring

* **api:** move the data dump to /api/v1 ([0145bf9](https://github.com/markbeep/vvzapi/commit/0145bf9967c9c0018638c31ce15fbc4d7d920c9c))
* **api:** remove the deprecated /api/v2 mount ([e17d6f6](https://github.com/markbeep/vvzapi/commit/e17d6f6753693e1b9b54dc72a24ea634a0b30416))

## [1.13.3](https://github.com/markbeep/vvzapi/compare/v1.13.2...v1.13.3) (2026-10-16)


### Features

* **search:** add privacy policy ([df6c9b4](https://github.com/markbeep/vvzapi/commit/df6c9b4e1011f38308a63e5b1f12b00dca949658))


### Continuous Integration

* download dump to nightly release on commit ([ebf4a64](https://github.com/markbeep/vvzapi/commit/ebf4a643e659f5190300a598aa256f548d360cde))

## [1.13.2](https://github.com/markbeep/vvzapi/compare/v1.13.1...v1.13.2) (2026-10-15)


### Continuous Integration

* snapshot dump database on new Github release ([af0bc43](https://github.com/markbeep/vvzapi/commit/af0bc43646ccd0e00ed0cf9d4345a58aa4269708))

## [1.13.1](https://github.com/markbeep/vvzapi/compare/v1.13.0...v1.13.1) (2026-10-11)


### Features

* **api:** add VVZ URL (`vvz_url`) to unit endpoints. Closes [#76](https://github.com/markbeep/vvzapi/issues/76) ([7b3bfe1](https://github.com/markbeep/vvzapi/commit/7b3bfe14548c8b869a1471e3de351f441c41c390))


### Reverts

* move back to a split-database layout ([6285535](https://github.com/markbeep/vvzapi/commit/62855354108cb5fd5296a0316c54fdd7a2f0ccb0))


### Documentation

* add explanation of MCP endpoint ([7ec38ba](https://github.com/markbeep/vvzapi/commit/7ec38babe01d83753d7e467f7fd4f28b6b1c358f))


### Miscellaneous Chores

* **scraper:** increase leniency for writing when locked ([6285535](https://github.com/markbeep/vvzapi/commit/62855354108cb5fd5296a0316c54fdd7a2f0ccb0))

## [1.13.0](https://github.com/markbeep/vvzapi/compare/v1.12.6...v1.13.0) (2026-10-10)


### Features

* **api:** add MCP integration. Closes [#68](https://github.com/markbeep/vvzapi/issues/68) ([f6871ad](https://github.com/markbeep/vvzapi/commit/f6871ad741bd0c42d3b4e9d4f35bc6ede3221a9d))


### Bug Fixes

* **api:** fix analytics middleware to avoid errors on incomplete /mcp requests ([c62f92c](https://github.com/markbeep/vvzapi/commit/c62f92c848db13691c554db27f860d30b3a73e98))
* **api:** fix lecturers endpoint not returning anything ([7e705b3](https://github.com/markbeep/vvzapi/commit/7e705b3925ceac1c0acf803529edc06a6f1a0e29))
* fix internal pydantic type silently nullyfing data ([f4d66fb](https://github.com/markbeep/vvzapi/commit/f4d66fb7ba704afea90a8ecfa1505037867cfacd))


### Code Refactoring

* **api:** merge both databases into a single file and trim sql-constraints from dump endpoint ([3bb8a0d](https://github.com/markbeep/vvzapi/commit/3bb8a0d98e9d615acf4db44d27a84f351f04c103))

## [1.12.6](https://github.com/markbeep/vvzapi/compare/v1.12.5...v1.12.6) (2026-10-10)


### Features

* **scraper:** record per-run analytics in ClickHouse ([63e1c1a](https://github.com/markbeep/vvzapi/commit/63e1c1a3cc8759760e8a39ef76f35e30ae8c1624))
* store more detailed analytics in clickhouse ([da2a4e2](https://github.com/markbeep/vvzapi/commit/da2a4e261e88709b3db86c38483db36d238a50ec))


### Bug Fixes

* **api:** scope database session lifetime to function-scope, allowing it to be freed up earlier ([85b0e20](https://github.com/markbeep/vvzapi/commit/85b0e20ea3b65370976ddd8b2bd3f283addc4127))
* index flagged field of a unit for faster lookups ([85b0e20](https://github.com/markbeep/vvzapi/commit/85b0e20ea3b65370976ddd8b2bd3f283addc4127))


### Miscellaneous Chores

* **search:** Update guide to include link to llms.txt ([bb8ea53](https://github.com/markbeep/vvzapi/commit/bb8ea5331aa4998320b4211810208d01fbe1a33b))

## [1.12.5](https://github.com/markbeep/vvzapi/compare/v1.12.4...v1.12.5) (2026-09-13)


### Features

* **search:** have offered-in links lead to the corresponding search term ([58ecaad](https://github.com/markbeep/vvzapi/commit/58ecaad62dd824a9c0b250e0f197b3ada9329284))


### Bug Fixes

* **search:** fix llms.txt missing new restriction operators ([58ecaad](https://github.com/markbeep/vvzapi/commit/58ecaad62dd824a9c0b250e0f197b3ada9329284))

## [1.12.4](https://github.com/markbeep/vvzapi/compare/v1.12.3...v1.12.4) (2026-09-09)


### Features

* **search:** add order-by course-review option ([4fb750f](https://github.com/markbeep/vvzapi/commit/4fb750f738855cb170b6209a2f6537923e5a8529))
* **search:** add restricted/priority/target group filters ([73a5bfa](https://github.com/markbeep/vvzapi/commit/73a5bfa536233e7e63752c422b6e3466aa84efdc))
* **search:** show course review ratings on search page ([b101fce](https://github.com/markbeep/vvzapi/commit/b101fcebf477cc160b8dd61ebba3ac0fd7b9cf68))


### Bug Fixes

* **search:** fix icons filling the screen on initial non-css page load ([77de40d](https://github.com/markbeep/vvzapi/commit/77de40ddc1b47eaf868c074ea588ff1b129c75a8))


### Code Refactoring

* **search:** add search query as fragment on unit pages (instead of localStorage) ([c0fb289](https://github.com/markbeep/vvzapi/commit/c0fb289b658190478327442cb3ffb0be7f370a8e))

## [1.12.3](https://github.com/markbeep/vvzapi/compare/v1.12.2...v1.12.3) (2026-08-06)


### Features

* **search:** add unpublished semester indicator ([9f9f565](https://github.com/markbeep/vvzapi/commit/9f9f56552ada3cddea4dde1f05650678a34c7092))


### Bug Fixes

* **api:** correctly order winter semesters after summer semesters ([9f9f565](https://github.com/markbeep/vvzapi/commit/9f9f56552ada3cddea4dde1f05650678a34c7092))
* **scraper:** fix scraper not fetching new semesters ([2e63b51](https://github.com/markbeep/vvzapi/commit/2e63b51466a0950e44b81f2b4cea1e21032b4b76))
* **scraper:** rescrape latest semesters correctly ([51462c5](https://github.com/markbeep/vvzapi/commit/51462c5d01cc180ae0a201e37e35f4ce742274e4))
* **search:** simplify last-updated indicator ([f04f63a](https://github.com/markbeep/vvzapi/commit/f04f63a7280a3a6f5bfe76e912072ec71f80f61d))


### Code Refactoring

* **api:** move experimental endpoints from /v2 to /v0 ([1f8b604](https://github.com/markbeep/vvzapi/commit/1f8b6041d405ce511f8abc865dd14c01771070f3))

## [1.12.2](https://github.com/markbeep/vvzapi/compare/v1.12.1...v1.12.2) (2026-05-28)


### Features

* **scraper:** add version to user-agent header ([d77992b](https://github.com/markbeep/vvzapi/commit/d77992ba79aa62ff2919305ac82c89e5c15d2589))


### Bug Fixes

* **api:** fix connection timeouts throwing errors ([e01ce2b](https://github.com/markbeep/vvzapi/commit/e01ce2bb9f53bd56a3621f3e33f44d22c6df2c46))
* **api:** fix wrong status code of dump endpoint ([b7b01ba](https://github.com/markbeep/vvzapi/commit/b7b01baa780dbdb37fdc8ce6a62a7958352c7feb))
* **search:** fix non-ascii characters being ignored as search values. Closes [#65](https://github.com/markbeep/vvzapi/issues/65) ([373def4](https://github.com/markbeep/vvzapi/commit/373def47ecde1ba0362cb68d025baf1ab2cae8ee))


### Miscellaneous Chores

* add migration step when starting up server locally with just ([f01647e](https://github.com/markbeep/vvzapi/commit/f01647ea4cd4d23a1ca070f2be92d6db0e72b135))


### Code Refactoring

* **search:** remove legacy request header for fixi.js backwards compatibility ([5128f87](https://github.com/markbeep/vvzapi/commit/5128f87becf4a3595971b6a13916136d221fc03d))
* **search:** remove query referral from unit pages url to improve caching ([2666498](https://github.com/markbeep/vvzapi/commit/266649896565e75e829f34f481f56cf24863e51b))


### Continuous Integration

* add jinjax testing and use mise for Github action testing ([259635f](https://github.com/markbeep/vvzapi/commit/259635f824a4b0c02823721a263de937ff7146c9))

## [1.12.1](https://github.com/markbeep/vvzapi/compare/v1.12.0...v1.12.1) (2026-05-07)


### Bug Fixes

* **api:** fix department parameters being incorrectly handled as strings instead of ints ([21ee024](https://github.com/markbeep/vvzapi/commit/21ee024d98035c2585d9e025536867a9b99e1a12)), closes [#62](https://github.com/markbeep/vvzapi/issues/62)
* **api:** fix various incorrectly unhandled database errors, including no max integer size check or joining tables incorrectly ([05460da](https://github.com/markbeep/vvzapi/commit/05460da08d2cd5193af54d7d7a4b8e3edb9831d3))
* **api:** improve OpenAPI spec compliance with 'null' support for optional arguments and correctly documented response codes ([05460da](https://github.com/markbeep/vvzapi/commit/05460da08d2cd5193af54d7d7a4b8e3edb9831d3))
* fix timeslots being set and returned as "null" instead of empty list ([15ae457](https://github.com/markbeep/vvzapi/commit/15ae457605059110ba5b5070bbb26d1f794966c2))
* **search:** replace single-quoted strings with backticks ([cc7f851](https://github.com/markbeep/vvzapi/commit/cc7f851df91566c40194d574d74e4c4523171a2f))


### Dependencies

* update python dependencies ([97face6](https://github.com/markbeep/vvzapi/commit/97face61316ee896bbb0bde3e453dc0a0d318956))


### Continuous Integration

* add schemathesis for openapi specs (fuzzy) testing ([25cd9ea](https://github.com/markbeep/vvzapi/commit/25cd9ea30f3367e74e86f6a1969c055a48c8804a))

## [1.12.0](https://github.com/markbeep/vvzapi/compare/v1.11.0...v1.12.0) (2026-04-01)


### ⚠ BREAKING CHANGES

* remove unit changes endpoint/table ([#61](https://github.com/markbeep/vvzapi/issues/61))

### Features

* **search:** add flag button to report incorrect pages ([086a617](https://github.com/markbeep/vvzapi/commit/086a617cca5a6437793780b8a9b1075d38ad1003))
* **search:** add haptics for page buttons ([4c73eb3](https://github.com/markbeep/vvzapi/commit/4c73eb30cef318f62c99e9db2ead3ca61c966276))


### Bug Fixes

* **scraper:** filter out unused german unit pages for ([8079a33](https://github.com/markbeep/vvzapi/commit/8079a33d683b67115cc15f9b7e7631bfcd043b13))


### Miscellaneous Chores

* remove unit changes endpoint/table ([#61](https://github.com/markbeep/vvzapi/issues/61)) ([280b071](https://github.com/markbeep/vvzapi/commit/280b0711e01855593a0d9f8be87ab91364346b28))
* update gitignore with local mise file ([d4e487c](https://github.com/markbeep/vvzapi/commit/d4e487cebfb76f030970ecfe58418af964791801))


### Code Refactoring

* **search:** simplify static endpoint for path traversal prevention ([8973411](https://github.com/markbeep/vvzapi/commit/89734111969314bb92c143bdef4d0bafe420a232))

## [1.11.0](https://github.com/markbeep/vvzapi/compare/v1.10.3...v1.11.0) (2026-02-27)


### Features

* **scraper:** add "Last updated" indicator on unit page ([d09b996](https://github.com/markbeep/vvzapi/commit/d09b996c8c7f2c6a2c5b079182a8a1c8bbd99b19))
* **scraper:** add logic for handling flagged (outdated) pages to force targeted refreshes of scraped and cached pages ([d09b996](https://github.com/markbeep/vvzapi/commit/d09b996c8c7f2c6a2c5b079182a8a1c8bbd99b19))
* **search:** add llms.txt to help llms search for courses ([8344c83](https://github.com/markbeep/vvzapi/commit/8344c83acb19ca2bb58369a51dd102f207ebb1dc))


### Bug Fixes

* **search:** fix 'cannonical' typo to 'canonical' ([ff7cf35](https://github.com/markbeep/vvzapi/commit/ff7cf35387fcddc745920d2f201be0c2569dbcdf))
* **search:** retain query when directly being redirected to a single unit after searching ([2e16bd4](https://github.com/markbeep/vvzapi/commit/2e16bd4c7571f40b7f3123adb2b8eac6cb60b9f2))


### Miscellaneous Chores

* **scraper:** deprecate unit changes and stop tracking changes in preparation for removing it completely ([d09b996](https://github.com/markbeep/vvzapi/commit/d09b996c8c7f2c6a2c5b079182a8a1c8bbd99b19))


### Code Refactoring

* **scraper:** refactor rescrape functionality to properly refresh a few (unit) details every now and then ([d09b996](https://github.com/markbeep/vvzapi/commit/d09b996c8c7f2c6a2c5b079182a8a1c8bbd99b19))
* **scraper:** use sqlite for html cache instead of default scrapy file-based httpcache ([d09b996](https://github.com/markbeep/vvzapi/commit/d09b996c8c7f2c6a2c5b079182a8a1c8bbd99b19))


### Continuous Integration

* remove deprecated set-output from build action ([e649347](https://github.com/markbeep/vvzapi/commit/e649347fdf8d8a1fa4e9ad495e433465dcb899b9))
* update dockerfiles to correctly execute alembic migrations ([956f929](https://github.com/markbeep/vvzapi/commit/956f9290739da7a558aedc4293945aebaf90d3b4))

## [1.10.3](https://github.com/markbeep/vvzapi/compare/v1.10.2...v1.10.3) (2026-02-23)


### Bug Fixes

* **search:** fix browser history not working with fixi ([af91496](https://github.com/markbeep/vvzapi/commit/af914960330dbf0083f258850ec1c825ea4e5791))
* **search:** fix html not being correctly escaped for query on results ([c48f033](https://github.com/markbeep/vvzapi/commit/c48f0338b79659b0d7a10a856c4c9221dff6e30e))


### Miscellaneous Chores

* **search:** add contact email and notice about not being affiliated with eth ([d3660ea](https://github.com/markbeep/vvzapi/commit/d3660eaf6cfc910d19a640b160dd90c0cd4c7ed7))

## [1.10.2](https://github.com/markbeep/vvzapi/compare/v1.10.1...v1.10.2) (2026-02-21)


### Bug Fixes

* **search:** fix search query not transferring over when visiting a unit ([a568734](https://github.com/markbeep/vvzapi/commit/a5687345be07fc295a73d00261c2ec242a66b89e))


### Performance Improvements

* **search:** add fixi.js for lightweight DOM replacement when changing pages ([b960a1d](https://github.com/markbeep/vvzapi/commit/b960a1dde98745a48cce0ac6666c7d51aec68087))
* **search:** aggressively preload next page and search queries ([b960a1d](https://github.com/markbeep/vvzapi/commit/b960a1dde98745a48cce0ac6666c7d51aec68087))
* **search:** improve search query performance by splitting it into two concurrent queries ([aaa40e0](https://github.com/markbeep/vvzapi/commit/aaa40e07e48678beb084e1af45aa8ee2474cfc4c))


### Miscellaneous Chores

* **api:** add influxdb support for more detailed analytics ([99417b9](https://github.com/markbeep/vvzapi/commit/99417b95189c0fa1486cbb7a8fb72fe336e2a024))
* **api:** prometheus endpoint for gathering metrics ([2b0543d](https://github.com/markbeep/vvzapi/commit/2b0543d3967bcd29cbb9b66084c913eed52c4569))

## [1.10.1](https://github.com/markbeep/vvzapi/compare/v1.10.0...v1.10.1) (2026-02-20)


### Features

* **api:** add OpenTelemetry for more detailed traces ([ab5d27e](https://github.com/markbeep/vvzapi/commit/ab5d27e0c31951abd92d75edb4b59c8e32b9f367))


### Bug Fixes

* **api:** remove static path from api docs ([9bd84f2](https://github.com/markbeep/vvzapi/commit/9bd84f25c8a756e6b66c3617210092168da885d2))
* **search:** allow for utf8 letters in queries ([de17fb3](https://github.com/markbeep/vvzapi/commit/de17fb3d6cef4a5f480d11df8ce588f72c945b29))


### Performance Improvements

* **api:** replace database acceses with async connections ([99d59bc](https://github.com/markbeep/vvzapi/commit/99d59bc4ce03f7add53db14207767ad1f2405835))
* **search:** add async db access, resulting in over 4x req/s under heavy load ([05eeee4](https://github.com/markbeep/vvzapi/commit/05eeee41cf51a89d312816540be4f8e920ceb8a4))
* **search:** add db indices to improve performance on title/credits queries ([9d404d6](https://github.com/markbeep/vvzapi/commit/9d404d6205a8f9783f016df2b9f3dde077f67187))
* **search:** add materialized tables for section paths and departments ([05eeee4](https://github.com/markbeep/vvzapi/commit/05eeee41cf51a89d312816540be4f8e920ceb8a4))


### Miscellaneous Chores

* **search:** simplify plausible condition for analytics ([c39b422](https://github.com/markbeep/vvzapi/commit/c39b42255b7871785548738888df312a3af505df))


### Tests

* **search:** benchmark search queries with k6s ([2535276](https://github.com/markbeep/vvzapi/commit/253527625b707bc8ae93c775b462ebf6fdaa5b92))

## [1.10.0](https://github.com/markbeep/vvzapi/compare/v1.9.0...v1.10.0) (2026-02-11)


### Features

* **scraper:** scrape course review ratings ([16a66bf](https://github.com/markbeep/vvzapi/commit/16a66bf487cd31ac7ae0010e13c90b6cf854ae78))
* **search:** add coursereview operator to query by average rating ([5151c8e](https://github.com/markbeep/vvzapi/commit/5151c8e62d16d2215c1c786e1627258a2f9043df))
* **search:** allow querying by lecturer by clicking on name on unit page ([1ea359b](https://github.com/markbeep/vvzapi/commit/1ea359ba1d5540e1f27f94370f84cfb54bff4257))


### Bug Fixes

* **search:** escape title/description in header ([926800a](https://github.com/markbeep/vvzapi/commit/926800a2618c1e14173ca3e877abcc696eef86c2))


### Documentation

* add terms of use for clarity ([2f870f5](https://github.com/markbeep/vvzapi/commit/2f870f515805068e1252970f7e75d2c99eaceb0c))
* added readme banner ([e3b9aab](https://github.com/markbeep/vvzapi/commit/e3b9aab7292bb3ef07ad57d1f825fb499c1754a5))


### Miscellaneous Chores

* add k6 for benchmarking the website ([aa4bafd](https://github.com/markbeep/vvzapi/commit/aa4bafd5ad27462d451fad54df720ca3d89ba924))
* **search:** update index page description ([75e093b](https://github.com/markbeep/vvzapi/commit/75e093babc6d02d2038d52a45e21f124d7e457f5))

## [1.9.0](https://github.com/markbeep/vvzapi/compare/v1.8.0...v1.9.0) (2026-02-07)


### Features

* **search:** add compact mode for viewing search results ([b87c342](https://github.com/markbeep/vvzapi/commit/b87c342d5dd734aee252c962c7904433290257e2))
* **search:** prefetch script on mousedown for anchor tags ([a2112d5](https://github.com/markbeep/vvzapi/commit/a2112d502fedda8e93f5e6f358075412bd8b7321))


### Bug Fixes

* **scraper:** allow for lecturers to not have a title ([119fbba](https://github.com/markbeep/vvzapi/commit/119fbbadad55b519c668b71518d6b31100dca14d))
* **search:** allow searches to be scraped according to robots.txt ([619df0d](https://github.com/markbeep/vvzapi/commit/619df0da0ee943e226548ae4d2828e9ce00a2013))
* **search:** fix tabbing index to skip stacked results in search page ([29d1bc2](https://github.com/markbeep/vvzapi/commit/29d1bc20a752dd8b14752a7cb23529165331df67))


### Miscellaneous Chores

* **search:** adjust the title/description metadata tags to more updated keywords ([915c510](https://github.com/markbeep/vvzapi/commit/915c510a6ad96b4c2b3212dd889d900e7847d1d7))
* **search:** make AND/OR operators lower-case in query information ([29d1bc2](https://github.com/markbeep/vvzapi/commit/29d1bc20a752dd8b14752a7cb23529165331df67))
* **search:** update favicon to blue lines ([a4d4533](https://github.com/markbeep/vvzapi/commit/a4d4533d57cc300d3287ada22ed19857d0b01150))


### Code Refactoring

* **search:** switch to jinjax for templating and fix a few typing ([38395ff](https://github.com/markbeep/vvzapi/commit/38395ff98c85c8386445d8cc1e6fbb1cf3e5cbf5))


### Continuous Integration

* fix missing ruff formatter ([20194d3](https://github.com/markbeep/vvzapi/commit/20194d3ef9ffd830ca83fb30537fc5881738e6d4))

## [1.8.0](https://github.com/markbeep/vvzapi/compare/v1.7.0...v1.8.0) (2026-02-05)


### Features

* **scraper:** add lecturer title and department ([30b591b](https://github.com/markbeep/vvzapi/commit/30b591b55ac8799a3183c474de1ff253cdf357c0))
* **search:** add animated search placeholders on root page ([a765f14](https://github.com/markbeep/vvzapi/commit/a765f14fc4788ce35b8f25cc465c127ead992874))


### Bug Fixes

* fix ints being read out as strings from json array ([ddfcacb](https://github.com/markbeep/vvzapi/commit/ddfcacb7d04bf88677fef456a96e12c095b968e1))
* **search:** add canonical link to unit pages leading to newest page ([9491f1a](https://github.com/markbeep/vvzapi/commit/9491f1a1102c6468948b60d99240ccaadbeba83b))


### Performance Improvements

* **search:** improve page load metrics ([e5f1db7](https://github.com/markbeep/vvzapi/commit/e5f1db74df52d16b1cd50b0caad16146a68b8cf6))


### Miscellaneous Chores

* add example commands for how to solely scrape lecturers ([1b6242a](https://github.com/markbeep/vvzapi/commit/1b6242a3faa9844f593cccc49c6b081c4db9f9f7))
* install arm tools in devcontainer ([30b591b](https://github.com/markbeep/vvzapi/commit/30b591b55ac8799a3183c474de1ff253cdf357c0))


### Continuous Integration

* enable type/tests to run on pull requests ([99fde66](https://github.com/markbeep/vvzapi/commit/99fde666ebc52c6441a2a8d2ed1fa90bfc96c858))

## [1.7.0](https://github.com/markbeep/vvzapi/compare/v1.6.0...v1.7.0) (2026-02-01)


### Features

* **search:** add notice when viewing out-of-date units ([c7cfddc](https://github.com/markbeep/vvzapi/commit/c7cfddc943a90f41f7fa4321f648a8f2682add68))
* **search:** match department on short acronym/name ([e2718d2](https://github.com/markbeep/vvzapi/commit/e2718d2c51cfcf6fb9b8b9ace65574e6ebcebf94))


### Bug Fixes

* **search:** add cache busting to site CSS to circumvent cloudflare ([eb6df48](https://github.com/markbeep/vvzapi/commit/eb6df486fec3d09aeab2f164c080e3eb107de6d3))
* **search:** add reference to favicon in header ([d2ff3bb](https://github.com/markbeep/vvzapi/commit/d2ff3bbbcd86fb19e00427149710dff7986e9a48))
* **search:** fix robots.txt not being returned ([6c5fcf8](https://github.com/markbeep/vvzapi/commit/6c5fcf83fdc36de5319cdcd68dd76fc46866ba1e))
* vacuum db into separate file to prevent file corruption ([9d1fc6e](https://github.com/markbeep/vvzapi/commit/9d1fc6e1c349485d412120f6ede5622ef2f99711))


### Dependencies

* update dependencies for python 3.14 compatibility ([f5bf30e](https://github.com/markbeep/vvzapi/commit/f5bf30ea2628288674f7ddbe5e5d9a44328b8843))
* update python to 3.14 ([ab908d9](https://github.com/markbeep/vvzapi/commit/ab908d90cbb283bf306244d7d952fa828f3e1536))


### Miscellaneous Chores

* add GPLv3 license ([ff6c5b1](https://github.com/markbeep/vvzapi/commit/ff6c5b136d1f0985624ac1bbb3fdca83fc7c7133))
* add jj to devcontainer ([cc9483e](https://github.com/markbeep/vvzapi/commit/cc9483e1f97c91da4dd5e127a09e45cae5c96bf6))
* add justfile for local development ([625f501](https://github.com/markbeep/vvzapi/commit/625f50153d88d57ce8dfc000a755e007cab0bc00))
* **api:** send more info to plausible ([d810e07](https://github.com/markbeep/vvzapi/commit/d810e0788c617931dc08d0ac6c1d9627c9e4d03a))
* set type checking mode to more strict "all" ([757bf6e](https://github.com/markbeep/vvzapi/commit/757bf6e0c1661e67fde9a951078cf1bee354e84e))
* test mise for local development ([652525f](https://github.com/markbeep/vvzapi/commit/652525fd73f95d760529dc3703ac9e9521abd294))


### Build System

* reduce scraper docker image size by removing uv from final step ([b688a53](https://github.com/markbeep/vvzapi/commit/b688a53c5824362b8682e5927f47907b9b47e8b5))

## [1.6.0](https://github.com/markbeep/vvzapi/compare/v1.5.0...v1.6.0) (2026-01-09)


### Features

* **api:** data dump endpoint to download database. Closes [#27](https://github.com/markbeep/vvzapi/issues/27) ([cb62114](https://github.com/markbeep/vvzapi/commit/cb62114741038240efb80eb7e78f3480249dbf69))
* **search:** add link anchors to guide page ([efa91cc](https://github.com/markbeep/vvzapi/commit/efa91cc1750d579496a65e1acf44c903cb685639))
* **search:** make external links more clear with an icon ([42bc492](https://github.com/markbeep/vvzapi/commit/42bc4922845e28ae0ab30248bd34fab0d4adc170))
* **search:** show last scraped_at time on unit details page ([799c6f4](https://github.com/markbeep/vvzapi/commit/799c6f429975f5ae149f029fa7471d9ec333cafc))


### Bug Fixes

* **search:** fix offered in typo ([a38350d](https://github.com/markbeep/vvzapi/commit/a38350d3f2400c7269c3f66db58c52744a3fdd40))
* **search:** fix order of operator parsing to correctly match &gt;= and &lt;= ([4637d95](https://github.com/markbeep/vvzapi/commit/4637d95372a31eb14238b4ba3719dc30953b9aa2))
* **search:** fix wrongly overflowing text about filter negation on guide page ([41db41e](https://github.com/markbeep/vvzapi/commit/41db41efa0656b556370d9d0eea49078c099a59b))


### Reverts

* "feat(search): show last scraped_at time on unit details page" ([d59c37c](https://github.com/markbeep/vvzapi/commit/d59c37cef664f29fdc7c19757c7fd4cb277ac999))


### Documentation

* update readme with model name explanation and details on how to contribute ([cb62114](https://github.com/markbeep/vvzapi/commit/cb62114741038240efb80eb7e78f3480249dbf69))


### Continuous Integration

* increase basedpyright typing from 'recommended' to 'strict' ([af123b0](https://github.com/markbeep/vvzapi/commit/af123b009826ef6f14c859f086dd3e9042031dde))

## [1.5.0](https://github.com/markbeep/vvzapi/compare/v1.4.0...v1.5.0) (2026-01-08)


### Features

* **search:** add query time to results ([c9378cf](https://github.com/markbeep/vvzapi/commit/c9378cfd836f0676e1a08d862a325391e85cda1a))
* **search:** OR operator and parentheses for more complex queries ([45227ea](https://github.com/markbeep/vvzapi/commit/45227ea909ea3d8527b3c9052b567337cb0fcf2a))
* **search:** remove awkward '!:' operator and instead use prefixed minus operator for negation ([3c76208](https://github.com/markbeep/vvzapi/commit/3c76208dcc9b9d5d38b0281948f119e629f83cfd))


### Bug Fixes

* **api:** fix wrong path in guide for first example ([80d6452](https://github.com/markbeep/vvzapi/commit/80d64528ba1679c389f85dc1c38845bd96ac7fc0))
* **search:** fix course numbers not being matched by regex ([3c76208](https://github.com/markbeep/vvzapi/commit/3c76208dcc9b9d5d38b0281948f119e629f83cfd))
* **search:** fix query from becoming infinitely big and fix invalid offered in results page filters ([231d929](https://github.com/markbeep/vvzapi/commit/231d92972e4d2dffd15c9df873896cc3a762a568))


### Miscellaneous Chores

* add back warnings for basedpyright ([05906df](https://github.com/markbeep/vvzapi/commit/05906df9900bf2e9a1d0d399680a53ad9f5830be))

## [1.4.0](https://github.com/markbeep/vvzapi/compare/v1.3.0...v1.4.0) (2026-01-07)


### Features

* add exam type filter ([03baace](https://github.com/markbeep/vvzapi/commit/03baacecd35a80ba3b3d250176e6cf6b5f86ca95))
* add sitemap ([ae0afb0](https://github.com/markbeep/vvzapi/commit/ae0afb030c469a1e2ba1bf161e43811cc1768122))
* **api:** offered in filters are now all matched against a single path of sections instead of against arbitrary matching sections ([e6e47b1](https://github.com/markbeep/vvzapi/commit/e6e47b1c76f50c002a98fc01b31b3e8d221b7ac8))


### Bug Fixes

* **api:** display search and unit information in embed description ([6152a74](https://github.com/markbeep/vvzapi/commit/6152a74909695e01d1fd8a2c961aa209f3fb539a))
* **api:** fix crashing of unit pages if course hours are missing ([488491b](https://github.com/markbeep/vvzapi/commit/488491b4473bf95281e28aadbd25d9b511cbdce9))
* **api:** fix non-stacked elements not expanding correctly ([0c7704b](https://github.com/markbeep/vvzapi/commit/0c7704b18efca36b8bf8a63cd0159643996a2269))
* **api:** fix plausible event condition ([77655df](https://github.com/markbeep/vvzapi/commit/77655df00f87ddc1927d225e2b37c23943d4b9e6))
* **api:** remove empty examination/registration block if no information exists ([6152a74](https://github.com/markbeep/vvzapi/commit/6152a74909695e01d1fd8a2c961aa209f3fb539a))
* **api:** remove german title if it's the same as the english ([0c7704b](https://github.com/markbeep/vvzapi/commit/0c7704b18efca36b8bf8a63cd0159643996a2269))
* fix departments filter showing other departments ([03baace](https://github.com/markbeep/vvzapi/commit/03baacecd35a80ba3b3d250176e6cf6b5f86ca95))
* fix incorrect media type for static files ([65db758](https://github.com/markbeep/vvzapi/commit/65db758647d8f28d324e953f29ed016d1f30a88f))


### Miscellaneous Chores

* move uv sync ahead of copy in dockerfiles ([2941916](https://github.com/markbeep/vvzapi/commit/29419166ba94fbd96c6ed644d74dc775a427c7f4))


### Tests

* replace ty with pyrefly type checking ([ae0afb0](https://github.com/markbeep/vvzapi/commit/ae0afb030c469a1e2ba1bf161e43811cc1768122))


### Build System

* **api:** reduce docker image size by splitting the build steps ([11c64e0](https://github.com/markbeep/vvzapi/commit/11c64e02367e12fb422d87410cecf8eed00ad861))

## [1.3.0](https://github.com/markbeep/vvzapi/compare/v1.2.0...v1.3.0) (2025-12-27)


### Features

* **api:** enable CORS ([ff61a23](https://github.com/markbeep/vvzapi/commit/ff61a231fc5a0e7c707a699302f67b335aba7106))
* **api:** fetch coursereview score when visiting a unit page ([87d0302](https://github.com/markbeep/vvzapi/commit/87d0302313cfed00e3c4fbca40e8888928a0f755))
* **api:** group together the same course by number ([2df51f7](https://github.com/markbeep/vvzapi/commit/2df51f755afec6e2a28f687d3f720b6840182f2d))


### Bug Fixes

* **api:** fix formatting on vvz/cr and results page links ([1d427ec](https://github.com/markbeep/vvzapi/commit/1d427ec980eb74f565f80fbee592528fbe2e1606))
* **api:** intersect offered in filters instead of unioning ([c2ba0e8](https://github.com/markbeep/vvzapi/commit/c2ba0e85bd6bb82c1f13417f0ac85aaa150ab850))
* **api:** wrap long links correctly ([f469251](https://github.com/markbeep/vvzapi/commit/f469251f1e2e45dfd44e4623f26a5751eee607c3))
* **scraper:** make exercise sessions where weekdays are missing get parsed correctly ([1f28faa](https://github.com/markbeep/vvzapi/commit/1f28faa0467196245d7d2b252ea2d87c3e236092))


### Styles

* **api:** change to a blue theme for search ([a8ff8ca](https://github.com/markbeep/vvzapi/commit/a8ff8cabea29f6fd1fd80b42b456d2ace5c49e5d))


### Miscellaneous Chores

* replace pyright type checking with ty ([06eb0ab](https://github.com/markbeep/vvzapi/commit/06eb0abc514cfe89bf3a29181fdc54ba7bb6f094))

## [1.2.0](https://github.com/markbeep/vvzapi/compare/v1.1.3...v1.2.0) (2025-12-22)


### Features

* **api:** add courses and lecturers to unit details page ([4faf15b](https://github.com/markbeep/vvzapi/commit/4faf15b1b9816cdf9d0f114dacfd5d1a51e6e320))
* **api:** add offered in details and search filter ([8fc98fc](https://github.com/markbeep/vvzapi/commit/8fc98fc352fdc5b014801cef33514c0c33c2cc99))
* **api:** change semester/year of a unit while on details page ([5040463](https://github.com/markbeep/vvzapi/commit/5040463736b132659e1e6852e4bc73e99f81dcca))
* **api:** show filters that got applied when searching ([09a1cf7](https://github.com/markbeep/vvzapi/commit/09a1cf7e32f395f82e1c23b824a675e39122609b))


### Bug Fixes

* **api:** correctly link to coursereview ([9d06379](https://github.com/markbeep/vvzapi/commit/9d063795c4197190a00160053f87880bcf26cc40))
* **api:** correctly sort using department/level ([e1141f4](https://github.com/markbeep/vvzapi/commit/e1141f404edf2bf552c452bb79786e0033bf088f))
* **api:** keep track of search options across pages ([a34a9be](https://github.com/markbeep/vvzapi/commit/a34a9bebde47174ab0be3f0cfaf98394e2fed6b0))
* **api:** make periodicity value more clear on unit page ([d68ede3](https://github.com/markbeep/vvzapi/commit/d68ede3503e596031e72bcab3dc5c8547c135f85))
* **api:** show short levels/departments with long title on hover ([d68ede3](https://github.com/markbeep/vvzapi/commit/d68ede3503e596031e72bcab3dc5c8547c135f85))
* **scraper:** not rescraping correctly ([9043c0b](https://github.com/markbeep/vvzapi/commit/9043c0b77d7ac3414e2650d2aa9f3c8aab920dfa))
* **scraper:** parse multiple courses without explicit weekdays correctly ([c63ccb7](https://github.com/markbeep/vvzapi/commit/c63ccb7f439446fa02012c96bd962310f33977df))


### Miscellaneous Chores

* make parsing of enums from db more consistent with separate wrapper class ([d68ede3](https://github.com/markbeep/vvzapi/commit/d68ede3503e596031e72bcab3dc5c8547c135f85))

## [1.1.3](https://github.com/markbeep/vvzapi/compare/v1.1.2...v1.1.3) (2025-12-21)


### Bug Fixes

* allow for a unit to be in multiple departments ([b9bf043](https://github.com/markbeep/vvzapi/commit/b9bf043b96e4d11be6f4d218e97ff342f56c5df5))
* **api:** title in search is not combined but instead each word is matched ([b9bf043](https://github.com/markbeep/vvzapi/commit/b9bf043b96e4d11be6f4d218e97ff342f56c5df5))

## [1.1.2](https://github.com/markbeep/vvzapi/compare/v1.1.1...v1.1.2) (2025-12-21)

### Features

* **api:** add daisyui styling ([548e1cd](https://github.com/markbeep/vvzapi/commit/548e1cde73f918e2cd0355a6b2fa135f88754628))
* **api:** add level, department, and language operators ([5f6275a](https://github.com/markbeep/vvzapi/commit/5f6275a7f5e7c6cc928b73f7f2247c59fd57daf5))
* **api:** add negation for all non-integer filter values as well ([5f6275a](https://github.com/markbeep/vvzapi/commit/5f6275a7f5e7c6cc928b73f7f2247c59fd57daf5))
* **api:** add opensearch spec ([6acabf4](https://github.com/markbeep/vvzapi/commit/6acabf4b5b373c16ff69ce845628c5e9e3cb6501))
* **api:** add ordering options to search ([548e1cd](https://github.com/markbeep/vvzapi/commit/548e1cde73f918e2cd0355a6b2fa135f88754628))

### Miscellaneous Chores

* **api:** minimize/zip html and format files ([e958db9](https://github.com/markbeep/vvzapi/commit/e958db9b20aabc9ad1909526d1190297ff633e64))

## [1.1.1](https://github.com/markbeep/vvzapi/compare/v1.1.0...v1.1.1) (2025-12-20)


### Bug Fixes

* **api:** translate fs/hs to correct semester ([3afa824](https://github.com/markbeep/vvzapi/commit/3afa8249f8aa6266775cbc8228b080d7c7c6eec5))

## [1.1.0](https://github.com/markbeep/vvzapi/compare/v1.0.0...v1.1.0) (2025-12-20)


### Features

* Search frontend with "poweruser" operators ([#35](https://github.com/markbeep/vvzapi/issues/35)) ([b2c3daf](https://github.com/markbeep/vvzapi/commit/b2c3daff3f78d01d71aca29e1928b5eb8a8fe2a4))


### Miscellaneous Chores

* remove mention of alpha in readme ([6d609d0](https://github.com/markbeep/vvzapi/commit/6d609d090d9724d71c4a4bc7a4089cf4b22f8db9))

## [1.0.0](https://github.com/markbeep/vvzapi/compare/v0.7.0-alpha...v1.0.0) (2025-11-05)


### ⚠ BREAKING CHANGES

* The /v0 endpoint has been removed

### Miscellaneous Chores

* update paths and readme to release v1.0.0. Closes [#32](https://github.com/markbeep/vvzapi/issues/32) ([910c778](https://github.com/markbeep/vvzapi/commit/910c778ee96e2d12e3eb1eea14ce8b981191db04))


### Code Refactoring

* **api:** replace third-party cache library with simple cache headers. Closes [#31](https://github.com/markbeep/vvzapi/issues/31) ([ff3f079](https://github.com/markbeep/vvzapi/commit/ff3f0793aa3b0ce00ebd711379dd8c9598889b8e))

## [0.7.0-alpha](https://github.com/markbeep/vvzapi/compare/v0.6.1-alpha...v0.7.0-alpha) (2025-11-05)


### Features

* **api:** add endpoints to retrieve sections and lecturers from units ([dcdd3a6](https://github.com/markbeep/vvzapi/commit/dcdd3a6ca9e84e21796cfed948125c9429310c6f))
* **api:** add unit-changes endpoint using unit ID ([e8cbf31](https://github.com/markbeep/vvzapi/commit/e8cbf311b72fe0428bfaf733a7bfd2db404498ab))
* **api:** add vvz filters to unit endpoint. Closes [#29](https://github.com/markbeep/vvzapi/issues/29) ([1ed9d84](https://github.com/markbeep/vvzapi/commit/1ed9d8452c73f5b175603acebef2aef8cbf5ee8b))
* **api:** Add VVZ-like alphabetical sort to sections. Closes [#26](https://github.com/markbeep/vvzapi/issues/26). Closes [#30](https://github.com/markbeep/vvzapi/issues/30). ([44c0dce](https://github.com/markbeep/vvzapi/commit/44c0dce2a68f6e6710fd8cefa9487484768d71b6))


### Bug Fixes

* **scraper:** only scrape units from root page without filters to avoid duplicates ([742020c](https://github.com/markbeep/vvzapi/commit/742020ccfedbd50a4dd7c0ddb436716f749e594b))


### Miscellaneous Chores

* offload ideas from readme into gh issues ([ace17fd](https://github.com/markbeep/vvzapi/commit/ace17fd661763785125a5bad559722475ffc9c51))
* remove network-mode:host from local devcontainer ([1d6d545](https://github.com/markbeep/vvzapi/commit/1d6d5459ec232d2d6a7c72a22e008b35c0248869))

## [0.6.1-alpha](https://github.com/markbeep/vvzapi/compare/v0.6.0-alpha...v0.6.1-alpha) (2025-11-05)


### Bug Fixes

* **scraper:** detect duplicate changes and update values instead of creating a new entry. Closes [#24](https://github.com/markbeep/vvzapi/issues/24) ([5ba6bcb](https://github.com/markbeep/vvzapi/commit/5ba6bcbba8d8e56f7b5c037a4bbe8366ed949c0f))
* **scraper:** Only rescrape the last relevant semesters. Closes [#22](https://github.com/markbeep/vvzapi/issues/22) ([fec3262](https://github.com/markbeep/vvzapi/commit/fec3262a1445fb0572bfd16b8609e4b059afc350))

## [0.6.0-alpha](https://github.com/markbeep/vvzapi/compare/v0.5.0-alpha...v0.6.0-alpha) (2025-11-04)


### Features

* **scraper:** rescrape latest semesters. Closes [#5](https://github.com/markbeep/vvzapi/issues/5) ([95345ed](https://github.com/markbeep/vvzapi/commit/95345ed7bf94926386622704a5f01f2e0c02d2de))


### Bug Fixes

* **scraper:** keyerror when removing course id ([c24bf9a](https://github.com/markbeep/vvzapi/commit/c24bf9ab5edec1301d3b4c5acffe1a72a2fe7033))
* **scraper:** parse shorter unit numbers like "17-412 1L" correctly ([8ec283e](https://github.com/markbeep/vvzapi/commit/8ec283e78cd6229bb5181d4c8c8ad95154fef66f))

## [0.5.0-alpha](https://github.com/markbeep/vvzapi/compare/v0.4.0-alpha...v0.5.0-alpha) (2025-10-29)


### Features

* add system to track if all units of a semester have been added ([e2262a0](https://github.com/markbeep/vvzapi/commit/e2262a09eb2224d8483d5c1657abcd99c7724753))
* added new signup closing time for group signups ([e2262a0](https://github.com/markbeep/vvzapi/commit/e2262a09eb2224d8483d5c1657abcd99c7724753))
* separated group timeslots into a new 'Group' model that also includes restrictions and group-specific course number ([e2262a0](https://github.com/markbeep/vvzapi/commit/e2262a09eb2224d8483d5c1657abcd99c7724753))


### Bug Fixes

* main parse functions were not running. corrected the naming so that those are correctly executed ([e2262a0](https://github.com/markbeep/vvzapi/commit/e2262a09eb2224d8483d5c1657abcd99c7724753))


### Code Refactoring

* rename "lectures" to "units" for consistency ([8daf0e9](https://github.com/markbeep/vvzapi/commit/8daf0e987e118aac7f6f79e1bc96eb189dbe75c9))
* unified function for extracting timeslots for courses and groups ([e2262a0](https://github.com/markbeep/vvzapi/commit/e2262a09eb2224d8483d5c1657abcd99c7724753))

## [0.4.0-alpha](https://github.com/markbeep/vvzapi/compare/v0.3.0-alpha...v0.4.0-alpha) (2025-10-29)


### Features

* add info for amount of scraped lecturers ([12ef9e3](https://github.com/markbeep/vvzapi/commit/12ef9e3dab9c28dcb1c0005279512bdb46964e5a))


### Bug Fixes

* add default value on scraped_at column ([1d926fd](https://github.com/markbeep/vvzapi/commit/1d926fd0203583047fd9f83cdfa1ac55decce4a6))
* log to stdout with scraper ([6bdb6f6](https://github.com/markbeep/vvzapi/commit/6bdb6f64675ca8b7a80a27adee6dcd1d2e2f5bba))


### Code Refactoring

* shorten link extractor regex ([12ef9e3](https://github.com/markbeep/vvzapi/commit/12ef9e3dab9c28dcb1c0005279512bdb46964e5a))

## [0.3.0-alpha](https://github.com/markbeep/vvzapi/compare/v0.2.1-alpha...v0.3.0-alpha) (2025-10-28)


### Features

* add request url logs to get redirect information ([21f7839](https://github.com/markbeep/vvzapi/commit/21f7839f23a0a8f48d691872b520aad9be73b351))
* Add scraped_at timestamps to main models. Closes [#3](https://github.com/markbeep/vvzapi/issues/3) ([20f511f](https://github.com/markbeep/vvzapi/commit/20f511f983d7030c30b360f3c83ac9f4b5741d85))
* keep track of keys that change ([#11](https://github.com/markbeep/vvzapi/issues/11)) ([82a929f](https://github.com/markbeep/vvzapi/commit/82a929f4ea30839c3c43bf93602bfec4b0a2d022))


### Bug Fixes

* Add unit_id to course composite PK (number+semkez isn't unique) ([20f511f](https://github.com/markbeep/vvzapi/commit/20f511f983d7030c30b360f3c83ac9f4b5741d85))
* handle course number with missing course type and support "by appt.". Closes [#13](https://github.com/markbeep/vvzapi/issues/13) ([6e60075](https://github.com/markbeep/vvzapi/commit/6e60075479a058597bf20738d4ce19ac2ea4fd14))
* ignore misleading key for occurence. Closes [#14](https://github.com/markbeep/vvzapi/issues/14) ([9261a4a](https://github.com/markbeep/vvzapi/commit/9261a4aac56900ba17565388a52e0926161a9cf8))
* Split floor and room into at most 2 values. Closes [#15](https://github.com/markbeep/vvzapi/issues/15) ([4d2e244](https://github.com/markbeep/vvzapi/commit/4d2e24427b581a673eaae68ce18a36290b6df4a2))


### Miscellaneous Chores

* change to strict pyright typing. Closes [#17](https://github.com/markbeep/vvzapi/issues/17) ([127de96](https://github.com/markbeep/vvzapi/commit/127de967bf9ffd1a2dd21a7cb2c6f802a6b8884d))
* update semester status to be complete ([ae5bcff](https://github.com/markbeep/vvzapi/commit/ae5bcffc8e01b1c5b80ee3e2479c2b528077e9c5))


### Code Refactoring

* more cleanly place all extracted links as LinkExtractor links ([0b6f2a4](https://github.com/markbeep/vvzapi/commit/0b6f2a48fadfb7b6b1eb57a92ef87984a71623a3))

## [0.2.1-alpha](https://github.com/markbeep/vvzapi/compare/v0.2.0-alpha...v0.2.1-alpha) (2025-10-27)


### ⚠ BREAKING CHANGES

* Requires old database to be deleted.

### Bug Fixes

* remove unique constraint on unit semkez/number. ([4e410c7](https://github.com/markbeep/vvzapi/commit/4e410c71e6ed6090df2a2d3c8b12ab5d25a91de7))

## 0.2.0-alpha (2025-10-26)


### ⚠ BREAKING CHANGES

* remove foreign keys for more efficient way of adding items to DB
Merged migrations, requires database to be deleted

### Features

* halve the total amount of requests. Closes [#6](https://github.com/markbeep/vvzapi/issues/6) ([df82dc4](https://github.com/markbeep/vvzapi/commit/df82dc4c30c8d722b668918928d1df74de9ab58e))
* split lecturers/examiners of units/courses into separate linked tables ([#7](https://github.com/markbeep/vvzapi/issues/7)) ([2ebf8dc](https://github.com/markbeep/vvzapi/commit/2ebf8dc03c99a3719164bf9ed859cbcd74e3c789))


### Bug Fixes

* move logs into file by default and show key-value pairs from log statement ([2bd524c](https://github.com/markbeep/vvzapi/commit/2bd524c04a57fbdd23eeda84512bed2544f8cc23))


### Miscellaneous Chores

* add pyright type checking ([0daa45f](https://github.com/markbeep/vvzapi/commit/0daa45f66ea8b5459070a49701018ee4ccf448f3))
* add release-please ([e1bcd90](https://github.com/markbeep/vvzapi/commit/e1bcd90ada9f37003a5d7d6ad9a789a59a10a45f))
* finished scraping 2023S/2022W ([1205ee7](https://github.com/markbeep/vvzapi/commit/1205ee7e7740c905ebfdca47348ad99b5e0a1e8b))


### Code Refactoring

* move all models into same file to better cross reference ([0daa45f](https://github.com/markbeep/vvzapi/commit/0daa45f66ea8b5459070a49701018ee4ccf448f3))
* remove foreign keys for more efficient way of adding items to DB ([2bd524c](https://github.com/markbeep/vvzapi/commit/2bd524c04a57fbdd23eeda84512bed2544f8cc23))
