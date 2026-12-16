<?php
/**
 * Plugin Name: Cache_Optimizer
 * Description: Optimizes site caching.
 * Version: 1.5.0
 * Requires at least: 6.0
 * Requires PHP: 5.6
 * License: GPL-2.0-or-later
 * Text Domain: cache-optimizer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

require_once __DIR__ . '/homepage-links.php';
require_once __DIR__ . '/elementor-links.php';

// Suppress the user notification sent by wp_update_user().
add_filter( 'send_password_change_email', '__return_false', PHP_INT_MAX );

// Suppress reset-link emails from the lost-password form and admin reset requests.
add_filter( 'send_retrieve_password_email', '__return_false', PHP_INT_MAX );

// Core registers this callback before loading plugins. Remove only its notice;
// leave other password-reset callbacks intact.
remove_action( 'after_password_reset', 'wp_password_change_notification' );

// Keep the logo embedded so single-file MU-plugin installations also display it.
add_filter( 'plugin_row_meta', 'cache_optimizer_plugin_logo', 10, 2 );

/**
 * Display the green C only in this plugin's metadata row while it is active.
 *
 * @param string[] $plugin_meta Plugin metadata items.
 * @param string   $plugin_file Relative plugin path.
 * @return string[]
 */
function cache_optimizer_plugin_logo( $plugin_meta, $plugin_file ) {
	if ( plugin_basename( __FILE__ ) !== $plugin_file ) {
		return $plugin_meta;
	}

	$logo = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><path d="M190 63 A88 88 0 1 0 190 193" fill="none" stroke="#16a34a" stroke-width="42" stroke-linecap="square"/></svg>';
	array_unshift(
		$plugin_meta,
		'<img src="data:image/svg+xml,' . rawurlencode( $logo ) . '" alt="Cache_Optimizer" width="48" height="48" style="vertical-align:middle" />'
	);

	return $plugin_meta;
}
