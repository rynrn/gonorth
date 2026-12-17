<?php
defined( 'ABSPATH' ) || exit;

add_filter( 'pre_update_option_wpseo_llms_txt_content_hash', 'gn_md_llms_keep_yoast_managed' );

function gn_md_llms_with_hint( string $content ): string {
	$heading = '## גרסאות Markdown';
	if ( preg_match( '/^' . preg_quote( $heading, '/' ) . '$/mu', $content ) ) {
		return $content;
	}
	$separator = "\n" === substr( $content, -1 ) ? "\n" : "\n\n";
	return $content . $separator . $heading . "\n\n"
		. 'בדפים שתומכים בגרסת Markdown, אפשר לבקש אותה מהכתובת הרגילה עם כותרת הבקשה `Accept: text/markdown`, '
		. 'או לפתוח את הכתובת עם `?gn_format=markdown` כאשר הדף מציע קישור ישיר. בדפים אחרים יש להשתמש בגרסת HTML.' . "\n";
}

// Yoast writes the file before saving its ownership hash. Extend only the
// exact file it just generated (or a verified refresh of that same file).
function gn_md_llms_keep_yoast_managed( $hash ) {
	if ( ! is_string( $hash ) || ! preg_match( '/^[a-f0-9]{32}$/D', $hash ) ) {
		return $hash;
	}
	$dir = function_exists( 'get_home_path' ) ? get_home_path() : ABSPATH;
	$dir = apply_filters( 'wpseo_llmstxt_filesystem_path', $dir );
	$file = trailingslashit( $dir ) . 'llms.txt';
	if ( ! is_file( $file ) || is_link( $file ) || ! is_readable( $file ) ) {
		return $hash;
	}
	$snapshot = file_get_contents( $file );
	if ( false === $snapshot || ! hash_equals( $hash, md5( $snapshot ) ) ) {
		return $hash;
	}
	$updated = gn_md_llms_with_hint( $snapshot );
	if ( $updated === $snapshot ) {
		return $hash;
	}
	$temp = tempnam( dirname( $file ), '.gn-llms-' );
	if ( false === $temp ) {
		return $hash;
	}
	$mode = fileperms( $file );
	$group = filegroup( $file );
	try {
		if ( dirname( $temp ) !== dirname( $file ) || false === $mode || false === $group
			|| ( filegroup( $temp ) !== $group && ! chgrp( $temp, $group ) )
			|| ! chmod( $temp, $mode & 0777 ) || strlen( $updated ) !== file_put_contents( $temp, $updated )
			|| file_get_contents( $file ) !== $snapshot || ! rename( $temp, $file ) ) {
			return $hash;
		}
		return md5( $updated );
	} finally {
		if ( is_file( $temp ) ) {
			unlink( $temp );
		}
	}
}
