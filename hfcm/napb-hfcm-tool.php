<?php
/**
 * Plugin Name: NAPB HFCM tool (temporary)
 * Description: Admin-only REST access to Header Footer Code Manager snippets so approved schema clean-ups can be applied remotely. Backs up every change. Remove when page optimisation is done.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }
add_action( 'rest_api_init', function () {
	$perm = function () { return current_user_can( 'manage_options' ); };
	register_rest_route( 'napb/v1', '/hfcm', array(
		array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function () {
			global $wpdb; $t = $wpdb->prefix . 'hfcm_scripts';
			$rows = $wpdb->get_results( "SELECT * FROM $t ORDER BY script_id", ARRAY_A );
			$rows = (array) $rows; foreach ( $rows as &$r ) { $r['sha1'] = sha1( (string) $r['snippet'] ); $r['decoded'] = html_entity_decode( (string) $r['snippet'] ); } unset( $r );
			return array( 'table' => $t, 'rows' => $rows );
		} ),
		array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( WP_REST_Request $q ) {
			global $wpdb; $t = $wpdb->prefix . 'hfcm_scripts';
			$id = (int) $q->get_param( 'id' ); $new = (string) $q->get_param( 'snippet' ); $expect = (string) $q->get_param( 'expect_sha1' );
			$old = $wpdb->get_var( $wpdb->prepare( "SELECT snippet FROM $t WHERE script_id=%d", $id ) );
			if ( null === $old ) { return new WP_Error( 'napb_hfcm_missing', 'No such snippet', array( 'status' => 404 ) ); }
			if ( sha1( $old ) !== $expect ) { return new WP_Error( 'napb_hfcm_changed', 'Snippet changed since review', array( 'status' => 409 ) ); }
			update_option( 'napb_hfcm_backup_' . $id . '_' . time(), $old, false );
			$store = ( false !== strpos( $old, '&lt;' ) ) ? htmlentities( $new ) : $new;
			$data = array( 'snippet' => $store );
			$cols = $wpdb->get_col( "SHOW COLUMNS FROM $t" );
			if ( in_array( 'last_revision_date', $cols, true ) ) { $data['last_revision_date'] = current_time( 'mysql' ); }
			$ok = $wpdb->update( $t, $data, array( 'script_id' => $id ) );
			return array( 'id' => $id, 'updated' => $ok, 'encoded' => $store !== $new, 'old_sha1' => sha1( $old ), 'new_sha1' => sha1( $store ) );
		} ),
	) );
} );
