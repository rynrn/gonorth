<?php
define( 'ABSPATH', __DIR__ . '/' );
function add_filter() {}
function home_url( $path ) { return 'https://example.test' . $path; }
function untrailingslashit( $value ) { return rtrim( $value, '/' ); }
require dirname( __DIR__ ) . '/includes/llms.php';

$original = "\xEF\xBB\xBF# GoNorth\n\n## Optional\n- [Sitemap](https://example.test/)\n";
$updated = gn_md_llms_with_hint( $original );
if ( ! str_starts_with( $updated, $original ) || ! str_contains( $updated, 'Accept: text/markdown' )
	|| ! str_contains( $updated, '?gn_format=markdown' ) || $updated !== gn_md_llms_with_hint( $updated )
	|| str_contains( $updated, 'סומק' ) ) {
	throw new RuntimeException( 'Expected a single generic Markdown access note, preserving the original bytes.' );
}
foreach ( array( 'ochel', 'atraktziot-main', 'batei-kafe', 'teva', 'yakavim', 'accommodation', 'restaurants-sub', 'tours', 'agalot-kafe' ) as $slug ) {
	if ( substr_count( $updated, "https://example.test/places/category/{$slug}/" ) !== 1 ) {
		throw new RuntimeException( "Missing or repeated active category: {$slug}" );
	}
}
foreach ( array( 'https://example.test/places/)', 'https://example.test/gd_place-sitemap.xml)' ) as $url ) {
	if ( substr_count( $updated, $url ) !== 1 ) {
		throw new RuntimeException( "Missing or repeated discovery link: {$url}" );
	}
}

	$heading = '## גרסאות Markdown';
$legacy = $heading . "\n\n"
		. 'בדפים שתומכים בגרסת Markdown, אפשר לבקש אותה מהכתובת הרגילה עם כותרת הבקשה `Accept: text/markdown`, '
		. 'או לפתוח את הכתובת עם `?gn_format=markdown` כאשר הדף מציע קישור ישיר. בדפים אחרים יש להשתמש בגרסת HTML.' . "\n";
$tail = "\n## Another section\nKeep me.\n";
foreach ( array( "\n", "\r\n" ) as $eol ) {
	$old = $original . str_replace( "\n", $eol, "\n" . $legacy ) . $tail;
	$migrated = gn_md_llms_with_hint( $old );
	if ( ! str_starts_with( $migrated, $original ) || ! str_ends_with( $migrated, $tail )
		|| substr_count( $migrated, $heading ) !== 1 || ! str_contains( $migrated, '/gd_place-sitemap.xml' )
		|| str_contains( $migrated, str_replace( "\n", $eol, $legacy ) )
		|| $migrated !== gn_md_llms_with_hint( $migrated ) ) {
		throw new RuntimeException( 'Expected a one-time migration preserving the surrounding bytes.' );
	}
}
echo "PASS: llms.txt original bytes, Markdown hints, HTML archives, sitemap, migration, idempotence\n";
