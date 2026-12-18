<?php
defined( 'ABSPATH' ) || exit;
$parser = WP_CONTENT_DIR . '/plugins/gonorth-markdown/includes/negotiation.php';
if ( is_readable( $parser ) && function_exists( 'add_cacheaction' ) ) {
	require_once $parser;
	add_cacheaction( 'cache_init', static function () {
		global $cache_enabled;
		if ( ! in_array( $_SERVER['REQUEST_METHOD'] ?? '', array( 'GET', 'HEAD' ), true ) ) {
			return;
		}
		if ( 'markdown' === ( $_GET['gn_format'] ?? null )
			|| gn_md_prefers_markdown( (string) ( $_SERVER['HTTP_ACCEPT'] ?? '' ) ) ) {
			$cache_enabled = false;
			if ( ! defined( 'DONOTCACHEPAGE' ) ) {
				define( 'DONOTCACHEPAGE', true );
			}
		}
	} );
}