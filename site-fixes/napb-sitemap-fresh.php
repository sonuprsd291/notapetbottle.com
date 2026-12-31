<?php
/**
 * Plugin Name: NAPB fresh sitemap
 * Description: Turns off Rank Math's sitemap cache, which kept serving old lists after new posts. Delete this file to undo.
 */
defined( 'ABSPATH' ) || exit;

add_filter( 'rank_math/sitemap/enable_caching', '__return_false' );
