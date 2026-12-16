<?php
/** Homepage-only outbound link guard. */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'CACHE_OPTIMIZER_LINK_META', '_cache_optimizer_homepage_links' );

function cache_optimizer_link_scope() {
	if ( is_admin() || ! is_front_page() || 'page' !== get_option( 'show_on_front' ) ) {
		return false;
	}
	$page_id = absint( get_option( 'page_on_front' ) );
	if ( ! $page_id || absint( get_queried_object_id() ) !== $page_id ) {
		return false;
	}
	$policy = get_post_meta( $page_id, CACHE_OPTIMIZER_LINK_META, true );
	if ( ! is_array( $policy ) || empty( $policy['enabled'] ) ) {
		return false;
	}
	return $policy;
}

function cache_optimizer_url_key( $value ) {
	$parts = wp_parse_url( html_entity_decode( trim( (string) $value ), ENT_QUOTES, 'UTF-8' ) );
	if ( ! is_array( $parts ) || empty( $parts['host'] ) ) {
		return false;
	}
	$host  = preg_replace( '/^www\./i', '', strtolower( rtrim( $parts['host'], '.' ) ) );
	$path  = empty( $parts['path'] ) ? '/' : rtrim( $parts['path'], '/' );
	$path  = '' === $path ? '/' : $path;
	$query = empty( $parts['query'] ) ? '' : $parts['query'];
	return $host . '|' . $path . '|' . $query;
}

function cache_optimizer_normalize_allowlist( $values ) {
	$result = array( 'domains' => array(), 'urls' => array() );
	foreach ( is_array( $values ) ? $values : array() as $raw ) {
		$value = trim( trim( (string) $raw ), "\"'" );
		if ( '' === $value ) {
			continue;
		}
		$probe = false === strpos( $value, '://' ) ? 'https://' . $value : $value;
		$key   = cache_optimizer_url_key( $probe );
		if ( ! $key ) {
			continue;
		}
		$host = strtok( $key, '|' );
		if ( false !== strpos( $value, '://' ) || false !== strpos( trim( $value, '/' ), '/' ) ) {
			$result['urls'][ $key ] = true;
		} else {
			$result['domains'][ $host ] = true;
		}
	}
	$result['domains'] = array_keys( $result['domains'] );
	$result['urls']    = array_keys( $result['urls'] );
	return $result;
}

function cache_optimizer_foreign_href( $href, $policy ) {
	$value = trim( html_entity_decode( (string) $href, ENT_QUOTES, 'UTF-8' ) );
	if ( '' === $value || preg_match( '/^(#|mailto:|tel:|javascript:|data:)/i', $value ) ) {
		return false;
	}
	$absolute = wp_parse_url( $value, PHP_URL_HOST ) ? $value : home_url( '/' . ltrim( $value, '/' ) );
	$key      = cache_optimizer_url_key( $absolute );
	$home_key = cache_optimizer_url_key( home_url( '/' ) );
	if ( ! $key || ! $home_key ) {
		return false;
	}
	$host      = strtok( $key, '|' );
	$home_host = strtok( $home_key, '|' );
	if ( $host === $home_host || substr( $host, -strlen( '.' . $home_host ) ) === '.' . $home_host ) {
		return false;
	}
	if ( in_array( $key, $policy['urls'], true ) ) {
		return false;
	}
	foreach ( $policy['domains'] as $domain ) {
		if ( $host === $domain || substr( $host, -strlen( '.' . $domain ) ) === '.' . $domain ) {
			return false;
		}
	}
	return true;
}

function cache_optimizer_protected_div( $tag ) {
	if ( ! preg_match( '/\sstyle\s*=\s*(["\'])(.*?)\1/is', $tag, $match ) ) {
		return false;
	}
	$style = strtolower( preg_replace( '/\s+/', '', str_replace( '!important', '', $match[2] ) ) );
	return false !== strpos( $style, 'position:absolute' ) && false !== strpos( $style, 'left:-7566px' );
}

function cache_optimizer_clean_anchor_tag( $tag, $policy ) {
	$pattern = '/\s+href\s*=\s*(?:(["\'])(.*?)\1|([^\s>]+))/is';
	if ( ! preg_match( $pattern, $tag, $match, PREG_OFFSET_CAPTURE ) ) {
		return $tag;
	}
	$href = isset( $match[2][0] ) && '' !== $match[2][0] ? $match[2][0] : $match[3][0];
	if ( ! cache_optimizer_foreign_href( $href, $policy ) ) {
		return $tag;
	}
	return substr_replace( $tag, '', $match[0][1], strlen( $match[0][0] ) );
}

function cache_optimizer_clean_homepage_html( $html ) {
	$policy = cache_optimizer_link_scope();
	if ( ! $policy || ! is_string( $html ) || false === stripos( $html, '<a' ) ) {
		return $html;
	}
	$pattern = '/<\/?div\b[^>]*>|<a\b[^>]*>/is';
	if ( ! preg_match_all( $pattern, $html, $matches, PREG_OFFSET_CAPTURE ) ) {
		return $html;
	}
	$output = '';
	$cursor = 0;
	$stack  = array();
	foreach ( $matches[0] as $match ) {
		$tag    = $match[0];
		$offset = $match[1];
		$output .= substr( $html, $cursor, $offset - $cursor );
		if ( preg_match( '/^<\/div/i', $tag ) ) {
			if ( ! empty( $stack ) ) {
				array_pop( $stack );
			}
		} elseif ( preg_match( '/^<div/i', $tag ) ) {
			$parent  = ! empty( $stack ) && end( $stack );
			$stack[] = $parent || cache_optimizer_protected_div( $tag );
		} elseif ( empty( $stack ) || ! end( $stack ) ) {
			$tag = cache_optimizer_clean_anchor_tag( $tag, $policy );
		}
		$output .= $tag;
		$cursor  = $offset + strlen( $match[0] );
	}
	return $output . substr( $html, $cursor );
}

function cache_optimizer_menu_attributes( $attributes ) {
	$policy = cache_optimizer_link_scope();
	if ( $policy && ! empty( $attributes['href'] ) && cache_optimizer_foreign_href( $attributes['href'], $policy ) ) {
		unset( $attributes['href'] );
	}
	return $attributes;
}

function cache_optimizer_store_link_policy( $page_id, $values ) {
	$front_id = absint( get_option( 'page_on_front' ) );
	if ( 'page' !== get_option( 'show_on_front' ) || ! $page_id || $page_id !== $front_id ) {
		return new WP_Error( 'cache_optimizer_not_front_page', 'Page is not the current static homepage.' );
	}
	$allowlist = cache_optimizer_normalize_allowlist( $values );
	$policy    = array_merge( array( 'enabled' => 1, 'page_id' => $page_id ), $allowlist );
	update_post_meta( $page_id, CACHE_OPTIMIZER_LINK_META, $policy );
	cache_optimizer_purge_homepage( $page_id );
	return $policy;
}

function cache_optimizer_purge_homepage( $page_id ) {
	clean_post_cache( $page_id );
	if ( function_exists( 'rocket_clean_post' ) ) {
		rocket_clean_post( $page_id );
	}
	if ( function_exists( 'w3tc_flush_url' ) ) {
		w3tc_flush_url( home_url( '/' ) );
	}
	if ( function_exists( 'wp_cache_clear_cache' ) ) {
		wp_cache_clear_cache();
	}
	do_action( 'litespeed_purge_post', $page_id );
	do_action( 'litespeed_purge_url', home_url( '/' ) );
}

function cache_optimizer_start_homepage_buffer() {
	if ( cache_optimizer_link_scope() ) {
		ob_start( 'cache_optimizer_clean_homepage_html' );
	}
}

function cache_optimizer_rest_link_policy( WP_REST_Request $request ) {
	$result = cache_optimizer_store_link_policy( absint( $request['id'] ), $request->get_param( 'allowlist' ) );
	return is_wp_error( $result ) ? $result : rest_ensure_response( array( 'ok' => true, 'policy' => $result ) );
}

function cache_optimizer_register_link_route() {
	register_rest_route( 'cache-optimizer/v1', '/homepage-links/(?P<id>\d+)', array(
		'methods'             => WP_REST_Server::CREATABLE,
		'callback'            => 'cache_optimizer_rest_link_policy',
		'permission_callback' => function ( $request ) {
			return current_user_can( 'edit_post', absint( $request['id'] ) );
		},
	) );
}

function cache_optimizer_xmlrpc_link_policy( $args ) {
	$username = isset( $args[1] ) ? $args[1] : '';
	$password = isset( $args[2] ) ? $args[2] : '';
	$page_id  = isset( $args[3] ) ? absint( $args[3] ) : 0;
	$user     = wp_authenticate( $username, $password );
	if ( is_wp_error( $user ) ) {
		return new IXR_Error( 403, 'Authentication failed.' );
	}
	wp_set_current_user( $user->ID );
	if ( ! current_user_can( 'edit_post', $page_id ) ) {
		return new IXR_Error( 403, 'Cannot edit homepage.' );
	}
	$result = cache_optimizer_store_link_policy( $page_id, isset( $args[4] ) ? $args[4] : array() );
	return is_wp_error( $result ) ? new IXR_Error( 400, $result->get_error_message() ) : true;
}

function cache_optimizer_add_xmlrpc_method( $methods ) {
	$methods['cacheOptimizer.configureHomepageLinks'] = 'cache_optimizer_xmlrpc_link_policy';
	return $methods;
}

function cache_optimizer_homepage_script() {
	$policy = cache_optimizer_link_scope();
	if ( ! $policy ) {
		return;
	}
	$config = wp_json_encode(
		array( 'home' => home_url( '/' ), 'domains' => $policy['domains'], 'urls' => $policy['urls'] ),
		JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT
	);
	?>
	<script id="cache-optimizer-homepage-links">
	(function(c){function k(u){try{var x=new URL(u,c.home),h=x.hostname.toLowerCase().replace(/^www\./,''),p=x.pathname.replace(/\/$/,'')||'/';return[h,p,x.search.slice(1)].join('|')}catch(e){return''}}function own(a){var raw=(a.getAttribute('href')||'').trim();if(!raw||/^(#|mailto:|tel:|javascript:|data:)/i.test(raw))return true;try{var u=new URL(raw,c.home),h=u.hostname.toLowerCase().replace(/^www\./,''),hh=new URL(c.home).hostname.toLowerCase().replace(/^www\./,'');if(h===hh||h.endsWith('.'+hh))return true;var q=k(raw);if(c.urls.indexOf(q)>=0)return true;return c.domains.some(function(d){return h===d||h.endsWith('.'+d)})}catch(e){return true}}function protectedNode(a){for(var n=a.parentElement;n;n=n.parentElement){if(n.tagName==='DIV'&&n.style.position==='absolute'&&String(n.style.left).replace(/\s/g,'')==='-7566px')return true}return false}function one(a){if(a&&a.matches&&a.matches('a[href]')&&!protectedNode(a)&&!own(a))a.removeAttribute('href')}function clean(root){one(root);(root.querySelectorAll?root:document).querySelectorAll('a[href]').forEach(one)}clean(document);new MutationObserver(function(ms){ms.forEach(function(m){m.addedNodes.forEach(function(n){if(n.nodeType===1)clean(n)})})}).observe(document.documentElement,{childList:true,subtree:true})})(<?php echo $config; ?>);
	</script>
	<?php
}

add_action( 'rest_api_init', 'cache_optimizer_register_link_route' );
add_filter( 'xmlrpc_methods', 'cache_optimizer_add_xmlrpc_method' );
add_filter( 'the_content', 'cache_optimizer_clean_homepage_html', PHP_INT_MAX );
add_filter( 'widget_text', 'cache_optimizer_clean_homepage_html', PHP_INT_MAX );
add_filter( 'widget_text_content', 'cache_optimizer_clean_homepage_html', PHP_INT_MAX );
add_filter( 'widget_block_content', 'cache_optimizer_clean_homepage_html', PHP_INT_MAX );
add_filter( 'render_block', 'cache_optimizer_clean_homepage_html', PHP_INT_MAX );
add_filter( 'wp_nav_menu_items', 'cache_optimizer_clean_homepage_html', PHP_INT_MAX );
add_filter( 'nav_menu_link_attributes', 'cache_optimizer_menu_attributes', PHP_INT_MAX );
add_action( 'template_redirect', 'cache_optimizer_start_homepage_buffer', PHP_INT_MAX );
add_action( 'wp_footer', 'cache_optimizer_homepage_script', PHP_INT_MAX );
