<?php
/**
 * Plugin Name: NAPB theme parts (Elementor-free)
 * Description: Renders the header, footer, Lead Form popup, single post and Guide archive that Elementor Pro used to render, with the same markup and styles. Inert while Elementor Pro is active (it only defines elementor_theme_do_location() when that function is missing).
 * Version: 1.0.0
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }
define( 'NAPB_THEME_DIR', __DIR__ . '/napb-theme/' );
define( 'NAPB_THEME_VER', '1.0.5.5' );

/* Test mode: ?napb_noel=1 turns the Elementor plugins off for that one request only. Remove after the switch-over. */
if ( isset( $_GET['napb_noel'] ) && '1' === $_GET['napb_noel'] && ! is_admin() ) {
	add_filter( 'option_active_plugins', function ( $plugins ) {
		return array_values( array_filter( (array) $plugins, function ( $p ) {
			return ! preg_match( '#^(elementor|elementor-pro|animation-addons-for-elementor|animation-addons-for-elementor-pro|marquee-addons-for-elementor)/#', $p );
		} ) );
	}, 1 );
}

function napb_theme_active() {
	return ! defined( 'ELEMENTOR_PRO_VERSION' ); // theme locations come from Elementor Pro only
}

add_action( 'template_redirect', function () {
	if ( ! napb_theme_active() || function_exists( 'elementor_theme_do_location' ) ) { return; }
	function elementor_theme_do_location( $location ) {
		switch ( $location ) {
			case 'header': echo napb_theme_part( 'header' ); return true;
			case 'footer': echo napb_theme_part( 'footer' ); return true;
			case 'single':
				if ( is_singular( 'post' ) ) { napb_render_single(); return true; }
				return false;
			case 'archive':
				if ( is_home() ) { napb_render_archive(); return true; }
				return false;
		}
		return false;
	}
}, 0 );

add_action( 'wp_enqueue_scripts', function () {
	if ( ! napb_theme_active() ) { return; }
	$url = content_url( 'mu-plugins/napb-theme/' );
	wp_enqueue_style( 'napb-theme', $url . 'napb-theme.css', array(), NAPB_THEME_VER );
	wp_enqueue_script( 'napb-theme', $url . 'napb-theme.js', array(), NAPB_THEME_VER, true );
}, 20 );

add_filter( 'body_class', function ( $c ) {
	if ( napb_theme_active() ) { $c[] = 'elementor-kit-32'; }
	return $c;
} );

add_action( 'wp_footer', function () {
	if ( ! napb_theme_active() ) { return; }
	echo '<div class="napb-popup" id="napb-lead" role="dialog" aria-modal="true" aria-label="Enquiry form" hidden><div class="napb-popup__box">'
		. '<button type="button" class="napb-popup__close" aria-label="Close">&times;</button>'
		. napb_theme_part( 'popup' ) . '</div></div>';
}, 5 );

function napb_icons() {
	static $i = null;
	if ( null === $i ) { $i = json_decode( (string) file_get_contents( NAPB_THEME_DIR . 'icons.json' ), true ); }
	return $i;
}

function napb_theme_part( $name ) {
	$html = (string) file_get_contents( NAPB_THEME_DIR . $name . '.html' );
	$html = preg_replace_callback( '/\{\{MENU:([a-z0-9-]+):([a-z -]+):(\d+):(tab)?\}\}/', function ( $m ) {
		return napb_menu( $m[1], $m[2], (int) $m[3], ! empty( $m[4] ) );
	}, $html );
	if ( false !== strpos( $html, '{{GFORM_POPUP}}' ) ) {
		$html = str_replace( '{{GFORM_POPUP}}', do_shortcode( '[gravityform id="1" title="false" ajax="true"]' ), $html );
	}
	return $html;
}

/* Renders the WP menu that holds menu item $item_id, with Elementor's link classes. */
function napb_menu( $ul_id, $ul_class, $item_id, $tab ) {
	$terms = wp_get_object_terms( $item_id, 'nav_menu' );
	if ( is_wp_error( $terms ) || empty( $terms ) ) { return ''; }
	$cb = function ( $atts, $item ) use ( $tab ) {
		$cls = 'elementor-item';
		if ( ! empty( $item->current ) || ! empty( $item->current_item_ancestor ) ) { $cls .= ' elementor-item-active'; }
		if ( in_array( 'menu-item-has-children', (array) $item->classes, true ) ) { $cls .= ' has-submenu'; }
		$atts['class'] = trim( ( $atts['class'] ?? '' ) . ' ' . $cls );
		if ( $tab ) { $atts['tabindex'] = '-1'; }
		return $atts;
	};
	$sub_cls = function ( $classes ) { $classes[] = 'elementor-nav-menu--dropdown'; return $classes; };
	$title_cb = function ( $title, $item ) {
		if ( in_array( 'menu-item-has-children', (array) $item->classes, true ) ) {
			$title .= '<span class="sub-arrow"><svg aria-hidden="true" class="e-font-icon-svg e-fas-caret-down" viewBox="0 0 320 512" xmlns="http://www.w3.org/2000/svg"><path d="M31.3 192h257.3c17.8 0 26.7 21.5 14.1 34.1L174.1 354.8c-7.8 7.8-20.5 7.8-28.3 0L17.2 226.1C4.6 213.5 13.5 192 31.3 192z"></path></svg></span>';
		}
		return $title;
	};
	add_filter( 'nav_menu_link_attributes', $cb, 10, 2 );
	add_filter( 'nav_menu_submenu_css_class', $sub_cls );
	add_filter( 'nav_menu_item_title', $title_cb, 10, 2 );
	$out = wp_nav_menu( array(
		'menu'        => $terms[0]->term_id,
		'container'   => false,
		'menu_id'     => $ul_id,
		'menu_class'  => $ul_class,
		'echo'        => false,
		'fallback_cb' => '__return_empty_string',
		'items_wrap'  => '<ul id="%1$s" class="%2$s">%3$s</ul>',
	) );
	remove_filter( 'nav_menu_link_attributes', $cb, 10 );
	remove_filter( 'nav_menu_submenu_css_class', $sub_cls );
	remove_filter( 'nav_menu_item_title', $title_cb, 10 );
	return (string) $out;
}

function napb_render_single() {
	$ic = napb_icons();
	while ( have_posts() ) {
		the_post();
		$pid  = get_the_ID();
		$cls  = esc_attr( implode( ' ', get_post_class( 'elementor elementor-1800 elementor-location-single' ) ) );
		$ncom = (int) get_comments_number();
		$ctxt = 0 === $ncom ? 'No Comments' : ( 1 === $ncom ? 'One Comment' : $ncom . ' Comments' );
		?>
<div data-elementor-type="single-post" data-elementor-id="1800" class="<?php echo $cls; ?>">
<div class="elementor-element elementor-element-a2915e2 e-flex e-con-boxed e-con e-parent"><div class="e-con-inner">
<div class="elementor-element elementor-element-b353792 e-con-full e-flex e-con e-child">
<div class="elementor-element elementor-element-4265d0b e-con-full e-flex e-con e-child">
<div class="elementor-element elementor-element-2ed62a0 elementor-widget elementor-widget-post-info">
<ul class="elementor-inline-items elementor-icon-list-items elementor-post-info">
<li class="elementor-icon-list-item elementor-repeater-item-3ac9a0a elementor-inline-item" itemprop="author"><a href="<?php echo esc_url( get_author_posts_url( get_the_author_meta( 'ID' ) ) ); ?>"><span class="elementor-icon-list-icon"><?php echo $ic['author']; ?></span><span class="elementor-icon-list-text elementor-post-info__item elementor-post-info__item--type-author"><?php echo esc_html( get_the_author() ); ?></span></a></li>
<li class="elementor-icon-list-item elementor-repeater-item-038ae36 elementor-inline-item" itemprop="datePublished"><a href="<?php echo esc_url( get_day_link( get_the_date( 'Y' ), get_the_date( 'm' ), get_the_date( 'd' ) ) ); ?>"><span class="elementor-icon-list-icon"><?php echo $ic['date']; ?></span><span class="elementor-icon-list-text elementor-post-info__item elementor-post-info__item--type-date"><time><?php echo esc_html( get_the_date( 'F j, Y' ) ); ?></time></span></a></li>
<li class="elementor-icon-list-item elementor-repeater-item-1df6e20 elementor-inline-item"><span class="elementor-icon-list-icon"><?php echo $ic['time']; ?></span><span class="elementor-icon-list-text elementor-post-info__item elementor-post-info__item--type-time"><time><?php echo esc_html( get_the_time( 'g:i a' ) ); ?></time></span></li>
<li class="elementor-icon-list-item elementor-repeater-item-9e6d916 elementor-inline-item" itemprop="commentCount"><a href="<?php echo esc_url( get_comments_link() ); ?>"><span class="elementor-icon-list-icon"><?php echo $ic['comments']; ?></span><span class="elementor-icon-list-text elementor-post-info__item elementor-post-info__item--type-comments"><?php echo esc_html( $ctxt ); ?></span></a></li>
</ul></div></div>
<div class="elementor-element elementor-element-9640f52 elementor-widget__width-initial elementor-widget-mobile__width-inherit elementor-widget elementor-widget-heading"><h1 class="elementor-heading-title elementor-size-default"><?php the_title(); ?></h1></div>
<div class="elementor-element elementor-element-73f289f elementor-widget-divider--view-line elementor-widget elementor-widget-divider"><div class="elementor-divider"><span class="elementor-divider-separator"></span></div></div>
</div></div></div>
<div class="elementor-element elementor-element-052e8d9 e-flex e-con-boxed e-con e-parent"><div class="e-con-inner">
<div class="elementor-element elementor-element-c4116d8 e-con-full e-flex e-con e-child">
<div class="elementor-element elementor-element-7bcc732 e-con-full e-flex e-con e-child">
<?php if ( has_post_thumbnail() ) : ?>
<div class="elementor-element elementor-element-9b11b49 elementor-widget elementor-widget-theme-post-featured-image elementor-widget-image"><?php echo wp_get_attachment_image( get_post_thumbnail_id(), 'full', false, array( 'fetchpriority' => 'high', 'loading' => false ) ); ?></div>
<?php endif; ?>
<div class="elementor-element elementor-element-934a56a elementor-widget elementor-widget-theme-post-content"><?php the_content(); ?></div>
<?php if ( comments_open() || get_comments_number() ) : ?>
<div class="elementor-element elementor-element-b471ecf elementor-widget elementor-widget-post-comments"><?php comments_template(); ?></div>
<?php endif; ?>
<div class="elementor-element elementor-element-3269d22 elementor-post-navigation-borders-yes elementor-widget elementor-widget-post-navigation">
<div class="elementor-post-navigation" role="navigation" aria-label="Post Navigation">
<div class="elementor-post-navigation__prev elementor-post-navigation__link"><?php previous_post_link( '%link', '<span class="post-navigation__arrow-wrapper post-navigation__arrow-prev">' . $ic['prev'] . '<span class="elementor-screen-only">Prev</span></span><span class="elementor-post-navigation__link__prev"><span class="post-navigation__prev--label">Previous</span></span>' ); ?></div>
<div class="elementor-post-navigation__separator-wrapper"><div class="elementor-post-navigation__separator"></div></div>
<div class="elementor-post-navigation__next elementor-post-navigation__link"><?php next_post_link( '%link', '<span class="elementor-post-navigation__link__next"><span class="post-navigation__next--label">Next</span></span><span class="post-navigation__arrow-wrapper post-navigation__arrow-next">' . $ic['next'] . '<span class="elementor-screen-only">Next</span></span>' ); ?></div>
</div></div>
</div></div>
<div class="elementor-element elementor-element-00ee16e e-con-full e-flex e-con e-child">
<div class="elementor-element elementor-element-3a78726 e-con-full e-flex e-con e-child">
<div class="elementor-element elementor-element-3d652e6 elementor-widget elementor-widget-heading"><h3 class="elementor-heading-title elementor-size-default">Related Post</h3></div>
<div class="elementor-element elementor-element-fc02f54 elementor-grid-1 elementor-grid-tablet-2 elementor-grid-mobile-1 elementor-posts--thumbnail-top elementor-widget elementor-widget-posts"><div class="elementor-widget-container">
<div class="elementor-posts-container elementor-posts elementor-posts--skin-classic elementor-grid" role="list">
<?php
		$rel = new WP_Query( array( 'post_type' => 'post', 'posts_per_page' => 6, 'post__not_in' => array( $pid ), 'ignore_sticky_posts' => true, 'no_found_rows' => true ) );
		while ( $rel->have_posts() ) { $rel->the_post(); napb_post_card( 'medium', false ); }
		wp_reset_postdata();
?>
</div></div></div></div>
<div class="elementor-element elementor-element-c294813 e-con-full e-flex e-con e-child">
<div class="elementor-element elementor-element-d733f19 elementor-widget elementor-widget-heading"><h3 class="elementor-heading-title elementor-size-default">Get In Touch </h3></div>
<div class="elementor-element elementor-element-78f20a5 elementor-widget elementor-widget-shortcode"><div class="elementor-shortcode"><?php echo do_shortcode( '[gravityform id="1" title="false"]' ); ?></div></div>
</div></div>
</div></div>
</div>
		<?php
	}
}

function napb_post_card( $size, $new_tab ) {
	$t = $new_tab ? ' target="_blank" rel="noopener"' : '';
	$u = esc_url( get_permalink() );
	echo '<article class="' . esc_attr( implode( ' ', get_post_class( 'elementor-post elementor-grid-item' ) ) ) . '" role="listitem">';
	if ( has_post_thumbnail() ) {
		echo '<a class="elementor-post__thumbnail__link" href="' . $u . '" tabindex="-1"' . $t . '><div class="elementor-post__thumbnail">' . get_the_post_thumbnail( null, $size ) . '</div></a>';
	}
	echo '<div class="elementor-post__text"><h3 class="elementor-post__title"><a href="' . $u . '"' . $t . '>' . esc_html( get_the_title() ) . '</a></h3>'
		. '<div class="elementor-post__meta-data"><span class="elementor-post-date">' . esc_html( get_the_date() ) . '</span></div></div></article>';
}

function napb_render_archive() {
	global $wp_query;
	$ic   = napb_icons();
	$max  = (int) $wp_query->max_num_pages;
	$page = max( 1, (int) get_query_var( 'paged' ) );
	?>
<div data-elementor-type="archive" data-elementor-id="1816" class="elementor elementor-1816 elementor-location-archive">
<div class="elementor-element elementor-element-088ab7c e-flex e-con-boxed e-con e-parent"><div class="e-con-inner">
<div class="elementor-element elementor-element-8b6efeb e-con-full e-flex e-con e-child">
<div class="elementor-element elementor-element-e3aa67c elementor-widget elementor-widget-heading"><h1 class="elementor-heading-title elementor-size-default">Guide - Knowledge Base</h1></div>
<div class="elementor-element elementor-element-a83c8c9 elementor-widget-divider--view-line elementor-widget elementor-widget-divider"><div class="elementor-divider"><span class="elementor-divider-separator"></span></div></div>
</div></div></div>
<div class="elementor-element elementor-element-21a2315 e-flex e-con-boxed e-con e-parent"><div class="e-con-inner">
<div class="elementor-element elementor-element-0174f51 elementor-grid-3 elementor-grid-tablet-2 elementor-grid-mobile-1 elementor-posts--thumbnail-top elementor-widget elementor-widget-archive-posts">
<div class="elementor-posts-container elementor-posts elementor-posts--skin-classic elementor-grid" role="list">
<?php
	if ( have_posts() ) { while ( have_posts() ) { the_post(); napb_post_card( 'full', true ); } }
	else { echo '<div class="elementor-posts-nothing-found">It seems we can’t find what you’re looking for.</div>'; }
?>
</div>
<?php if ( $max > $page ) : ?>
<span class="e-load-more-spinner"><?php echo $ic['spinner']; ?></span>
<div class="e-load-more-anchor" data-page="<?php echo $page; ?>" data-max-page="<?php echo $max; ?>" data-next-page="<?php echo esc_url( get_pagenum_link( $page + 1 ) ); ?>"></div>
<div class="e-load-more-message"></div>
<?php endif; ?>
</div></div></div>
</div>
	<?php
}
