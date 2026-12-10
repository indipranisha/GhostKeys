# PHP hosting adapter

PHP 8.1+ with cURL. This adapter is deployed at https://ghostkeys.prateekdubey.in/telemetry/index.php. All ten routes passed strict Google validation and appeared in Google Realtime on 10 December 2026. See the root googleanaytics.md and docs/analytics evidence.

Run `php -l collector.php`, `php collector_test.php` and `python3 -m unittest -v test_http` with PHP on PATH. Local checks passed on PHP 8.6.0. The loopback harness uses no live key and stops afterward.

Keep ghostkeys-metrics-private/streams.json outside all document roots, directly beneath the hosting home. Folder 0700, configuration 0600. Never package or publish private keys. The public telemetry folder and its Apache rules must be web-readable; package rules with mode 0644. Keep directory indexing off and enforce the 1024-byte body limit.

The app identifier is hashed and converted to Google's positive numeric-pair format. There is one upstream attempt, a 1-second connect and 2.5-second total deadline, strict TLS verification, and no redirect/retry/queue. A bounded attempt can finish after a client disconnects; no later backfill occurs.

The validation template is only for temporary deployment testing under a random filename. It runs once and returns no private key values. Remove its public script after use. GET returns 404 even while the template exists; confirm actual removal in File Manager rather than inferring absence from GET alone.

The publisher acknowledgement and collection-key approval were completed explicitly. Public staging archives and validation scripts were moved to recoverable hosting Trash. Archives may return 403 under existing website rules even after removal; this is not evidence that they remain in the website directory. No broad server policy, DNS or Cloudflare configuration was changed.
