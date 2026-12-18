<?php
defined( 'ABSPATH' ) || exit;

add_filter( 'pre_update_option_wpseo_llms_txt_content_hash', 'gn_md_llms_keep_yoast_managed' );

function gn_md_llms_with_hint( string $content ): string {
	$heading = '## גרסאות Markdown';
	$legacy = $heading . "\n\n"
		. 'בדפים שתומכים בגרסת Markdown, אפשר לבקש אותה מהכתובת הרגילה עם כותרת הבקשה `Accept: text/markdown`, '
		. 'או לפתוח את הכתובת עם `?gn_format=markdown` כאשר הדף מציע קישור ישיר. בדפים אחרים יש להשתמש בגרסת HTML.' . "\n";
	$base = untrailingslashit( home_url( '/' ) );
	$hint = $heading . "\n\n"
		. 'בעמודים שתומכים ב-Markdown, מומלץ להעדיף אותו לקריאת תוכן העמוד: שלחו את הכותרת `Accept: text/markdown`, '
		. 'או הוסיפו את הפרמטר `?gn_format=markdown` לכתובת (או `&gn_format=markdown` אם כבר יש פרמטרים). '
		. 'אם לא התקבלה תשובת Markdown, קראו את עמוד ה-HTML הרגיל.' . "\n\n"
		. "### איתור מקומות (HTML)\n\n"
		. "- [כל המקומות]({$base}/places/)\n";
	$categories = array(
		'ochel'           => 'אוכל ושתייה',
		'atraktziot-main' => 'אטרקציות',
		'batei-kafe'      => 'בתי קפה',
		'teva'            => 'טבע',
		'yakavim'         => 'יקבים',
		'accommodation'   => 'לינה',
		'restaurants-sub' => 'מסעדות',
		'tours'           => 'סיורים',
		'agalot-kafe'     => 'עגלות קפה',
	);
	foreach ( $categories as $slug => $label ) {
		$hint .= "- [{$label}]({$base}/places/category/{$slug}/)\n";
	}
	$hint .= "- [מפת אתר XML ישירה של עמודי המקומות, כחלופה]({$base}/gd_place-sitemap.xml)\n";

	// Replace only the exact legacy block, not Yoast-generated sections or any
	// other notes a site owner may have added.
	foreach ( array( "\n", "\r\n" ) as $eol ) {
		$old = str_replace( "\n", $eol, $legacy );
		if ( preg_match( '/^' . preg_quote( $old, '/' ) . '/mu', $content, $matches, PREG_OFFSET_CAPTURE ) ) {
			return substr_replace( $content, str_replace( "\n", $eol, $hint ), $matches[0][1], strlen( $old ) );
		}
	}
	if ( preg_match( '/^' . preg_quote( $heading, '/' ) . '\r?$/mu', $content ) ) {
		return $content;
	}
	$separator = "\n" === substr( $content, -1 ) ? "\n" : "\n\n";
	return $content . $separator . $hint;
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
