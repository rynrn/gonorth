<?php
define( 'ABSPATH', __DIR__ . '/' );
function add_filter() {}
function get_option( $key, $default = false ) { return $default; }
require dirname( __DIR__ ) . '/includes/llms.php';

$original = "\xEF\xBB\xBF# GoNorth\n\n## Optional\n- [Sitemap](https://example.test/)\n";
$updated = gn_md_llms_with_hint( $original );
if ( ! str_starts_with( $updated, $original ) || ! str_contains( $updated, 'Accept: text/markdown' )
	|| ! str_contains( $updated, '?gn_format=markdown' ) || $updated !== gn_md_llms_with_hint( $updated )
	|| str_contains( $updated, 'סומק' ) ) {
	throw new RuntimeException( 'Expected a single generic Markdown access note, preserving the original bytes.' );
}
echo "PASS: llms.txt original bytes, two hints, generic scope, idempotence\n";