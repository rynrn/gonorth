<?php
// Run with PHP CLI. Only the negotiation policy is loaded; no WordPress instance required.
define( 'ABSPATH', __DIR__ );
require dirname( __DIR__ ) . '/includes/negotiation.php';

$cases = array(
	array( 'text/markdown', true ),
	array( 'TEXT/MARKDOWN; charset=utf-8', true ),
	array( 'text/html', false ),
	array( '*/*', false ),
	array( 'text/*', false ),
	array( 'text/markdown;q=0,*/*;q=1', false ),
	array( 'text/markdown;q=0.2,text/html;q=0.9', false ),
	array( 'text/html;q=0.2,text/markdown;q=0.9', true ),
	array( 'text/html,text/markdown', false ),
	array( 'text/markdown;q=oops', false ),
	array( 'text/markdown;q=2', false ),
	array( '', false ),
);
foreach ( $cases as list( $header, $expected ) ) {
	if ( gn_md_prefers_markdown( $header ) !== $expected ) {
		throw new RuntimeException( 'Unexpected result for Accept: ' . $header );
	}
}
echo "Negotiation cases passed: " . count( $cases ) . PHP_EOL;

if ( gn_md_valid_ids( array( 123, '456', -12, '78junk', array( 1 ), true, 1.5, '0' ) ) !== array( 123, 456 ) ) {
	throw new RuntimeException( 'Malformed IDs must not broaden the opt-in list' );
}
echo "Strict allowlist case passed\n";
