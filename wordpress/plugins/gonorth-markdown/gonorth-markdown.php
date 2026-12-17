<?php
/**
 * Plugin Name: GoNorth Markdown
 * Description: Opt-in Markdown representation for explicitly selected public GoNorth content.
 * Version: 0.2.0
 * Requires PHP: 7.4
 */
defined( 'ABSPATH' ) || exit;

require_once __DIR__ . '/includes/negotiation.php';
require_once __DIR__ . '/includes/llms.php';

add_action( 'template_redirect', 'gn_md_serve', 20 );
add_filter( 'the_content', 'gn_md_add_discovery_link', 99 );
add_action( 'wp_head', 'gn_md_head_alternate' );
add_action( 'gonorth_listing_card_after_title', 'gn_md_card_link' );

function gn_md_eligible( WP_Post $post ): bool {
	static $safe = array();
	$ids = get_option( 'gonorth_markdown_post_ids', array() );
	$sitewide = '1' === (string) get_option( 'gonorth_markdown_sitewide', '0' );
	if ( ! in_array( $post->post_type, array( 'post', 'page', 'gd_place' ), true )
		|| ( 'page' === $post->post_type && in_array( $post->ID, array( (int) get_option( 'page_for_posts' ), (int) get_option( 'page_on_front' ) ), true ) )
		|| 'publish' !== $post->post_status || '' !== $post->post_password
		|| ! is_post_publicly_viewable( $post ) || ! class_exists( 'DOMDocument' )
		|| ( ! $sitewide && ( ! is_array( $ids ) || ! in_array( $post->ID, gn_md_valid_ids( $ids ), true ) ) ) ) {
		return false;
	}
	if ( ! isset( $safe[ $post->ID ] ) ) {
		$safe[ $post->ID ] = '' !== trim( $post->post_content ) && gn_md_supported_content( $post->post_content );
	}
	return $safe[ $post->ID ];
}

function gn_md_discovery_enabled( WP_Post $post ): bool {
	return ! is_user_logged_in() && '1' === (string) get_option( 'gonorth_markdown_discovery', '0' ) && gn_md_eligible( $post );
}

function gn_md_alternate_url( WP_Post $post ): string {
	if ( ! gn_md_discovery_enabled( $post ) ) {
		return '';
	}
	$canonical = get_permalink( $post );
	return $canonical ? add_query_arg( 'gn_format', 'markdown', $canonical ) : '';
}

function gn_md_head_alternate(): void {
	if ( ! is_singular() || is_preview() || is_feed() || is_embed() ) {
		return;
	}
	$post = get_queried_object();
	$url = $post instanceof WP_Post ? gn_md_alternate_url( $post ) : '';
	if ( $url ) {
		printf( '<link rel="alternate" type="text/markdown" href="%s" />' . "\n", esc_url( $url ) );
	}
}

function gn_md_card_link( int $post_id ): void {
	if ( ! function_exists( 'gonorth_place_search_scope' ) || ! gonorth_place_search_scope() ) {
		return;
	}
	$post = get_post( $post_id );
	$url = $post instanceof WP_Post ? gn_md_alternate_url( $post ) : '';
	if ( $url ) {
		printf( '<a href="%s" class="gn-card__markdown" aria-label="גרסת Markdown לקריאה אוטומטית: %s">גרסת Markdown</a>', esc_url( $url ), esc_attr( get_the_title( $post ) ) );
	}
}

function gn_md_add_discovery_link( string $content ): string {
	static $added = false;
	if ( $added || ! is_singular() || ! in_the_loop() || ! is_main_query()
		|| is_preview() || is_feed() || is_embed() ) {
		return $content;
	}
	$post = get_queried_object();
	$url = $post instanceof WP_Post && get_the_ID() === $post->ID ? gn_md_alternate_url( $post ) : '';
	if ( ! $url ) {
		return $content;
	}
	$added = true;
	return '<p class="gn-markdown-discovery"><a href="' . esc_url( $url ) . '">גרסת Markdown לקריאה אוטומטית</a></p>' . $content;
}

function gn_md_serve(): void {
	$method = $_SERVER['REQUEST_METHOD'] ?? '';
	if ( ! in_array( $method, array( 'GET', 'HEAD' ), true )
		|| ! is_singular( array( 'post', 'page', 'gd_place' ) ) || is_feed() || is_embed()
		|| is_preview() || is_404() || headers_sent() ) {
		return;
	}
	$post = get_queried_object();
	if ( ! $post instanceof WP_Post || ! gn_md_eligible( $post ) ) {
		return;
	}
	// Append, rather than replace, existing Vary headers (e.g. Accept-Encoding).
	header( 'Vary: Accept', false );
	$direct = 'markdown' === ( $_GET['gn_format'] ?? null ) && gn_md_discovery_enabled( $post );
	if ( is_user_logged_in() || ( ! $direct && ! gn_md_prefers_markdown( (string) ( $_SERVER['HTTP_ACCEPT'] ?? '' ) ) )
		|| ! class_exists( 'DOMDocument' ) ) {
		return;
	}

	$canonical = get_permalink( $post );
	if ( ! $canonical ) {
		return;
	}
	// Stored public editorial content only. Never render comments, account chrome,
	// shortcodes, embeds, or authenticated/dynamic page controls.
	$html = wpautop( $post->post_content );
	$dom = new DOMDocument();
	if ( ! $dom->loadHTML( '<html><head><meta charset="UTF-8"></head><body>' . $html . '</body></html>', LIBXML_NONET | LIBXML_NOERROR | LIBXML_NOWARNING ) ) {
		return;
	}
	$body = $dom->getElementsByTagName( 'body' )->item( 0 );
	if ( ! $body ) {
		return;
	}
	$markdown = "# " . gn_md_text( get_the_title( $post ) ) . "\n\n" . trim( gn_md_node( $body, $canonical ) );
	if ( 'gd_place' === $post->post_type ) {
		$markdown .= gn_md_place( (int) $post->ID );
	}
	$markdown .= "\n\n" . gn_md_link( 'עמוד המקור', $canonical, $canonical ) . "\n";
	$markdown = preg_replace( "/\n{3,}/", "\n\n", $markdown );

	nocache_headers();
	header( 'Cache-Control: private, no-store, max-age=0' );
	header( 'Content-Type: text/markdown; charset=UTF-8' );
	header( 'X-Content-Type-Options: nosniff' );
	if ( $direct ) {
		header( 'X-Robots-Tag: noindex' );
	}
	if ( 'GET' === $method ) {
		echo $markdown; // Plain Markdown, never HTML.
	}
	exit;
}

// Conditional or dynamic blocks/shortcodes are not safe to mirror from storage.
function gn_md_supported_content( string $content ): bool {
	if ( preg_match( '/\[(?:\/?)[a-zA-Z_][a-zA-Z0-9_-]*\b[^\]\n]*\]/', $content ) ) {
		return false;
	}
	$allowed = array( 'core/paragraph', 'core/heading', 'core/list', 'core/list-item',
		'core/table', 'core/quote', 'core/separator', 'core/image' );
	$pending = parse_blocks( $content );
	while ( $pending ) {
		$block = array_pop( $pending );
		if ( null === $block['blockName'] ) {
			continue;
		}
		if ( ! in_array( $block['blockName'], $allowed, true )
			|| array_diff( array_keys( $block['attrs'] ), array( 'level', 'ordered', 'start', 'reversed', 'align', 'id', 'sizeSlug', 'linkDestination', 'width', 'height', 'isStackedOnMobile', 'hasFixedLayout' ) ) ) {
			return false;
		}
		foreach ( $block['innerBlocks'] as $child ) {
			$pending[] = $child;
		}
	}
	return true;
}

function gn_md_text( string $text ): string {
	return strtr( preg_replace( '/\s+/u', ' ', $text ) ?? '', array(
		'\\' => '\\\\', '<' => '&lt;', '>' => '&gt;', '[' => '\[', ']' => '\]',
		'*' => '\*', '_' => '\_', '#' => '\#', '|' => '\|',
	) );
}

function gn_md_link( string $label, string $href, string $base ): string {
	$href = trim( $href );
	if ( '' === $href || preg_match( '/[\x00-\x1f\x7f\\\\]/', $href ) ) {
		return $label;
	}
	if ( 0 === strpos( $href, '//' ) ) {
		$href = (string) wp_parse_url( $base, PHP_URL_SCHEME ) . ':' . $href;
	} elseif ( '#' === $href[0] ) {
		$href = strtok( $base, '#' ) . $href;
	} elseif ( '?' === $href[0] ) {
		$href = strtok( $base, '?#' ) . $href;
	} else {
		$href = WP_Http::make_absolute_url( $href, $base );
	}
	$scheme = strtolower( (string) wp_parse_url( $href, PHP_URL_SCHEME ) );
	if ( ! in_array( $scheme, array( 'http', 'https', 'tel', 'mailto' ), true )
		|| ( in_array( $scheme, array( 'http', 'https' ), true ) && ! wp_parse_url( $href, PHP_URL_HOST ) ) ) {
		return $label;
	}
	return '[' . trim( $label ) . '](' . str_replace( array( ' ', '(', ')', '<', '>', "\r", "\n" ), array( '%20', '%28', '%29', '%3C', '%3E', '', '' ), $href ) . ')';
}

function gn_md_node( DOMNode $node, string $base ): string {
	if ( XML_TEXT_NODE === $node->nodeType ) {
		return gn_md_text( $node->nodeValue );
	}
	if ( XML_ELEMENT_NODE !== $node->nodeType ) {
		return '';
	}
	$tag = strtolower( $node->nodeName );
	if ( in_array( $tag, array( 'script', 'style', 'nav', 'footer', 'form', 'iframe', 'template', 'noscript', 'svg' ), true )
		|| $node->hasAttribute( 'hidden' ) || 'true' === $node->getAttribute( 'aria-hidden' ) ) {
		return '';
	}
	if ( 'table' === $tag ) {
		return gn_md_table( $node, $base );
	}
	$content = '';
	foreach ( $node->childNodes as $child ) {
		$content .= gn_md_node( $child, $base );
	}
	if ( preg_match( '/^h([1-6])$/', $tag, $heading ) ) {
		return "\n\n" . str_repeat( '#', (int) $heading[1] ) . ' ' . trim( $content ) . "\n\n";
	}
	switch ( $tag ) {
		case 'a':
			return gn_md_link( $content, $node->getAttribute( 'href' ), $base );
		case 'br':
			return "\n";
		case 'li':
			return "\n- " . trim( $content ) . "\n";
		case 'td':
		case 'th':
			return trim( $content ) . ' | ';
		case 'tr':
			return "\n" . rtrim( $content, ' |' ) . "\n";
		case 'p':
		case 'div':
		case 'section':
		case 'article':
		case 'ul':
		case 'ol':
		case 'table':
			return "\n\n" . trim( $content ) . "\n\n";
		default:
			return $content;
	}
}

function gn_md_place( int $id ): string {
	if ( ! function_exists( 'gonorth_get_place_data' ) || ! class_exists( 'GoNorth_Place_Data' ) ) {
		return '';
	}
	$data = gonorth_get_place_data( $id );
	if ( ! is_array( $data ) ) {
		return '';
	}
	$lines = array();
	$location = GoNorth_Place_Data::format_location( $data['address'] ?? '', $data['city'] ?? '' );
	if ( '' !== $location ) {
		$lines[] = '- כתובת: ' . gn_md_text( $location );
	}
	if ( ! empty( $data['phone'] ) ) {
		$lines[] = '- טלפון: ' . gn_md_text( (string) $data['phone'] );
	}
	if ( ! empty( $data['website'] ) ) {
		$site = gn_md_link( 'אתר המקום', (string) $data['website'], get_permalink( $id ) );
		if ( 'אתר המקום' !== $site ) {
			$lines[] = '- ' . $site;
		}
	}
	foreach ( GoNorth_Place_Data::format_business_hours( (string) ( $data['business_hours'] ?? '' ) ) as $day => $hours ) {
		if ( is_string( $hours ) && '' !== $hours ) {
			$lines[] = '- ' . gn_md_text( $day . ': ' . $hours );
		}
	}
	return $lines ? "\n\n## פרטי ביקור\n\n" . implode( "\n", $lines ) : '';
}

function gn_md_table( DOMElement $table, string $base ): string {
	$rows = array();
	$has_header = false;
	$width = 0;
	foreach ( $table->getElementsByTagName( 'tr' ) as $tr ) {
		$cells = array();
		foreach ( $tr->childNodes as $cell ) {
			if ( ! $cell instanceof DOMElement || ! in_array( $cell->tagName, array( 'th', 'td' ), true ) ) {
				continue;
			}
			if ( ! $rows && 'th' === $cell->tagName ) {
				$has_header = true;
			}
			$text = '';
			foreach ( $cell->childNodes as $child ) {
				$text .= gn_md_node( $child, $base );
			}
			$text = trim( $text );
			$cells[] = preg_replace( '/\s*\n\s*/', '<br>', $text );
		}
		if ( $cells ) {
			$rows[] = $cells;
			$width = max( $width, count( $cells ) );
		}
	}
	if ( ! $width ) {
		return '';
	}
	$line = static function ( array $cells ) use ( $width ): string {
		return '| ' . implode( ' | ', array_pad( $cells, $width, '' ) ) . ' |';
	};
	$output = array(
		$line( $has_header ? array_shift( $rows ) : array() ),
		$line( array_fill( 0, $width, '---' ) ),
	);
	foreach ( $rows as $cells ) {
		$output[] = $line( $cells );
	}
	return "\n\n" . implode( "\n", $output ) . "\n\n";
}
