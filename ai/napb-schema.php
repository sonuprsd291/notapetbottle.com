<?php
/**
 * Plugin Name: NAPB Schema
 * Description: One Organization entity for Not A PET Bottle (merged into Rank Math's graph) and Service schema on the buyer pages.
 * Version: 1.0.0
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

add_filter( 'rank_math/json_ld', function ( $data, $jsonld ) {
	if ( ! is_array( $data ) ) { return $data; }
	$home   = 'https://www.notapetbottle.com/';
	$org_id = $home . '#organization';
	$old_id = $home . '#person';
	$desc   = 'Not A PET Bottle supplies packaged drinking water and natural mineral water in 1-litre NPB-PLA™ bottles (0% PET, industrially compostable), labelled for hotels, restaurants, weddings, events, offices and private-label brands across India.';

	foreach ( $data as $k => $node ) {
		if ( ! is_array( $node ) || empty( $node['@id'] ) || $node['@id'] !== $old_id ) { continue; }
		$node['@type']       = 'Organization';
		$node['@id']         = $org_id;
		$node['name']        = 'Not A PET Bottle';
		$node['url']         = $home;
		$node['description'] = $desc;
		$node['telephone']   = '+91 93111 05270';
		$node['email']       = 'info@notapetbottle.com';
		$node['address']     = array(
			'@type'           => 'PostalAddress',
			'@id'             => $home . '#address',
			'streetAddress'   => 'Unit No. 582, Vegas Mall, Sector 14, Dwarka',
			'addressLocality' => 'New Delhi',
			'addressRegion'   => 'Delhi',
			'postalCode'      => '110074',
			'addressCountry'  => 'IN',
		);
		$node['areaServed']   = array( '@type' => 'Country', 'name' => 'India' );
		$node['contactPoint'] = array( array(
			'@type'             => 'ContactPoint',
			'telephone'         => '+91 93111 05270',
			'email'             => 'info@notapetbottle.com',
			'contactType'       => 'sales',
			'areaServed'        => 'IN',
			'availableLanguage' => array( 'English', 'Hindi' ),
		) );
		$node['sameAs']    = array( 'https://www.instagram.com/iamnotapetbottle' );
		$node['knowsAbout'] = array( 'PLA bottled water', 'White-label bottled water', 'Private-label bottled water', 'Packaged drinking water', 'Natural mineral water', 'Hotel bottled water', 'Wedding and event water bottles', 'Office water supply' );
		$data[ $k ] = $node;
	}

	// Point every reference to the old Person id at the Organization.
	$fix = function ( $v ) use ( &$fix, $old_id, $org_id ) {
		if ( is_array( $v ) ) {
			foreach ( $v as $kk => $vv ) {
				if ( '@id' === $kk && $vv === $old_id ) { $v[ $kk ] = $org_id; } else { $v[ $kk ] = $fix( $vv ); }
			}
		}
		return $v;
	};
	$data = $fix( $data );

	// Buyer pages: Service instead of Article.
	$services = array(
		3510 => array( 'White-label water', 'Custom-label drinking water and mineral water in NPB-PLA™ bottles with your logo' ),
		3511 => array( 'Bottled water for hotels and restaurants', 'Filled, labelled PLA bottled water for hotel rooms, restaurants and banquets' ),
		3512 => array( 'Wedding and event water bottles', 'Personalised drinking water in NPB-PLA™ bottles for weddings and events' ),
		3513 => array( 'Office water supply', 'Branded bottled water in NPB-PLA™ bottles for offices, meeting rooms and corporate events' ),
	);
	$pid = is_singular() ? get_queried_object_id() : 0;
	if ( isset( $services[ $pid ] ) && isset( $data['richSnippet'] ) ) {
		$url = get_permalink( $pid );
		$data['richSnippet'] = array(
			'@type'            => 'Service',
			'@id'              => $url . '#service',
			'name'             => $services[ $pid ][0],
			'serviceType'      => $services[ $pid ][0],
			'description'      => $services[ $pid ][1] . ', delivered across India.',
			'provider'         => array( '@id' => $org_id ),
			'areaServed'       => array( '@type' => 'Country', 'name' => 'India' ),
			'url'              => $url,
			'mainEntityOfPage' => array( '@id' => $url . '#webpage' ),
		);
	}
	return $data;
}, 99, 2 );
