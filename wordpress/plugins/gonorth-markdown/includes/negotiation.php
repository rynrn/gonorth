<?php
defined( 'ABSPATH' ) || exit;

function gn_md_prefers_markdown( string $accept ): bool {
	$markdown = 0.0;
	$html = -1.0;
	foreach ( explode( ',', strtolower( $accept ) ) as $entry ) {
		$parts = array_map( 'trim', explode( ';', $entry ) );
		$type = array_shift( $parts );
		if ( ! in_array( $type, array( 'text/markdown', 'text/html' ), true ) ) {
			continue;
		}
		$weight = 1.0;
		foreach ( $parts as $part ) {
			if ( preg_match( '/^q\s*=\s*(.*)$/D', $part, $matches ) ) {
				$weight = preg_match( '/^(?:0(?:\.[0-9]{0,3})?|1(?:\.0{0,3})?)$/D', $matches[1] ) ? (float) $matches[1] : 0.0;
				break;
			}
		}
		if ( 'text/markdown' === $type ) {
			$markdown = max( $markdown, $weight );
		} else {
			$html = max( $html, $weight );
		}
	}
	return $markdown > 0 && $markdown > $html;
}

function gn_md_valid_ids( array $ids ): array {
	$valid = array();
	foreach ( $ids as $value ) {
		if ( ( is_int( $value ) && $value > 0 )
			|| ( is_string( $value ) && preg_match( '/^[1-9][0-9]*$/D', $value ) && (string) (int) $value === $value ) ) {
			$valid[] = (int) $value;
		}
	}
	return $valid;
}
