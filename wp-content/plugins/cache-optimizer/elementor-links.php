<?php
if (!defined('ABSPATH')) {
    return;
}

if (!defined('MORD_ELEMENTOR_REST_VERSION')) {
    define('MORD_ELEMENTOR_REST_VERSION', '0.4.0');
}

// Видалення лише власного елемента з повторною перевіркою сховища.
if (!trait_exists('MORD_Elementor_Removal', false)) {
    trait MORD_Elementor_Removal
    {
        public function remove_link(WP_REST_Request $request)
        {
            $input = $this->validated_input($request, false);
            if (is_wp_error($input)) {
                return $input;
            }
            $document = $this->get_elementor_document($input['page_id']);
            if (is_wp_error($document)) {
                return $document;
            }
            $elements = $this->get_elements($document);
            if (is_wp_error($elements)) {
                return $elements;
            }
            $owned = $this->find_element_by_id($elements, $input['element_id']);
            if (!$owned) {
                return $this->absent_removal($input);
            }
            $mismatch = $this->removal_target_mismatch($owned, $input);
            if (is_wp_error($mismatch)) {
                return $mismatch;
            }
            return $this->remove_owned_element($input, $document, $elements);
        }

        private function absent_removal($input)
        {
            return new WP_REST_Response(
                $this->response_data($input, 'absent', [
                    'removed' => false,
                    'storage_verified' => true,
                ]),
                200
            );
        }

        private function removal_target_mismatch($owned, $input)
        {
            $owned_html =
                isset($owned['settings']['html']) && is_string($owned['settings']['html'])
                    ? $owned['settings']['html']
                    : '';
            if (!$this->html_has_target($owned_html, $input['target_url'])) {
                return new WP_Error(
                    'mord_marker_target_mismatch',
                    'The managed Elementor marker belongs to a different target and was not removed.',
                    ['status' => 409]
                );
            }
            return null;
        }

        private function remove_owned_element($input, $document, $elements)
        {
            $before_hash = hash('sha256', wp_json_encode($elements));
            if (!$this->remove_element_by_id($elements, $input['element_id'])) {
                return new WP_Error(
                    'mord_elementor_remove_failed',
                    'The managed Elementor element could not be removed.',
                    ['status' => 500]
                );
            }
            $save_result = $this->save_cleanup($document, $elements);
            if (is_wp_error($save_result)) {
                return $save_result;
            }
            clean_post_cache($input['page_id']);
            return $this->verify_cleanup($input, $document, $before_hash);
        }

        private function save_cleanup($document, $elements)
        {
            $save_result = $document->save(['elements' => $elements]);
            if (is_wp_error($save_result)) {
                return $save_result;
            }
            if (false === $save_result) {
                return new WP_Error(
                    'mord_elementor_remove_save_failed',
                    'Elementor rejected the cleanup save.',
                    ['status' => 500]
                );
            }
            return $save_result;
        }

        private function verify_cleanup($input, $document, $before_hash)
        {
            $stored = $this->get_elements($document);
            if (is_wp_error($stored)) {
                return $stored;
            }
            if ($this->find_element_by_id($stored, $input['element_id'])) {
                return new WP_Error(
                    'mord_elementor_remove_not_persisted',
                    'The managed Elementor element remained after cleanup.',
                    ['status' => 500]
                );
            }
            return new WP_REST_Response(
                $this->response_data($input, 'removed', [
                    'removed' => true,
                    'storage_verified' => true,
                    'before_hash' => $before_hash,
                    'after_hash' => hash('sha256', wp_json_encode($stored)),
                ]),
                200
            );
        }
    }
}
// Керована публікація віджета з перевіркою запису та відображення.
if (!trait_exists('MORD_Elementor_Publishing', false)) {
    trait MORD_Elementor_Publishing
    {
        public function publish_link(WP_REST_Request $request)
        {
            $input = $this->validated_input($request, true);
            if (is_wp_error($input)) {
                return $input;
            }
            $document = $this->get_elementor_document($input['page_id']);
            if (is_wp_error($document)) {
                return $document;
            }
            $elements = $this->get_elements($document);
            if (is_wp_error($elements)) {
                return $elements;
            }
            return $this->publish_document($input, $document, $elements);
        }

        private function publish_document($input, $document, $elements)
        {
            $before_hash = hash('sha256', wp_json_encode($elements));
            $managed = $this->find_element_by_id($elements, $input['element_id']);
            $conflict = $this->publication_marker_conflict($managed, $input);
            if (is_wp_error($conflict)) {
                return $conflict;
            }
            $existing = $this->find_target($elements, $input['target_url']);
            if ($managed) {
                $existing = $managed;
            }
            if ($existing) {
                return $this->existing_publication($input, $document, $existing, $before_hash);
            }
            $parent_id = $this->append_html_widget($elements, $input);
            return $this->save_publication($input, $document, $elements, $parent_id, $before_hash);
        }

        private function publication_marker_conflict($managed, $input)
        {
            if ($managed) {
                $managed_html = isset($managed['settings']['html'])
                    ? (string) $managed['settings']['html']
                    : '';
                if (!$this->html_has_target($managed_html, $input['target_url'])) {
                    return new WP_Error(
                        'mord_marker_conflict',
                        'This marker is already assigned to a different Elementor element.',
                        ['status' => 409]
                    );
                }
            }
            return null;
        }

        private function existing_publication($input, $document, $existing, $before_hash)
        {
            return new WP_REST_Response(
                $this->response_data($input, 'already_present', [
                    'already_present' => true,
                    'marker_owned' =>
                        isset($existing['id']) &&
                        hash_equals($input['element_id'], (string) $existing['id']),
                    'storage_verified' => true,
                    'render_verified' => $this->html_has_target(
                        (string) $document->get_content(),
                        $input['target_url']
                    ),
                    'element_id' => isset($existing['id']) ? $existing['id'] : null,
                    'parent_id' => isset($existing['parent_id']) ? $existing['parent_id'] : null,
                    'before_hash' => $before_hash,
                    'after_hash' => $before_hash,
                ]),
                200
            );
        }

        private function append_html_widget(&$elements, $input)
        {
            $widget = [
                'id' => $input['element_id'],
                'elType' => 'widget',
                'widgetType' => 'html',
                'isInner' => false,
                'settings' => ['html' => $input['html']],
                'elements' => [],
            ];
            $parent_id = null;
            if (!$this->append_to_last_parent($elements, $widget, $parent_id)) {
                $this->append_new_root($elements, $widget, $input['marker'], $parent_id);
            }
            return $parent_id;
        }

        private function save_publication($input, $document, $elements, $parent_id, $before_hash)
        {
            $save_result = $document->save(['elements' => $elements]);
            if (is_wp_error($save_result)) {
                return $save_result;
            }
            if (false === $save_result) {
                return new WP_Error(
                    'mord_elementor_save_failed',
                    'Elementor rejected the document save.',
                    ['status' => 500]
                );
            }
            clean_post_cache($input['page_id']);
            return $this->verify_publication($input, $document, $parent_id, $before_hash);
        }

        private function verify_publication($input, $document, $parent_id, $before_hash)
        {
            $stored = $this->get_elements($document);
            if (is_wp_error($stored)) {
                return $stored;
            }
            $storage_match = $this->find_target($stored, $input['target_url']);
            $stored_by_marker = $this->find_element_by_id($stored, $input['element_id']);
            $rendered = (string) $document->get_content();
            $render_verified = $this->html_has_target($rendered, $input['target_url']);
            $storage_verified = (bool) $storage_match && (bool) $stored_by_marker;
            if (!$storage_verified) {
                return new WP_Error(
                    'mord_elementor_save_not_persisted',
                    'Elementor returned success but the new widget was not found in storage.',
                    ['status' => 500]
                );
            }
            return $this->publication_response(
                $input,
                $parent_id,
                $before_hash,
                $stored,
                $render_verified
            );
        }

        private function publication_response(
            $input,
            $parent_id,
            $before_hash,
            $stored,
            $render_verified
        ) {
            return new WP_REST_Response(
                $this->response_data($input, 'published', [
                    'already_present' => false,
                    'marker_owned' => true,
                    'storage_verified' => true,
                    'render_verified' => $render_verified,
                    'element_id' => $input['element_id'],
                    'parent_id' => $parent_id,
                    'before_hash' => $before_hash,
                    'after_hash' => hash('sha256', wp_json_encode($stored)),
                ]),
                201
            );
        }
    }
}
// Перевірка наявності посилання та належності керованого елемента.
if (!trait_exists('MORD_Elementor_Status', false)) {
    trait MORD_Elementor_Status
    {
        public function get_status(WP_REST_Request $request)
        {
            $input = $this->validated_input($request, false);
            if (is_wp_error($input)) {
                return $input;
            }
            $document = $this->get_elementor_document($input['page_id']);
            if (is_wp_error($document)) {
                return $document;
            }
            $elements = $this->get_elements($document);
            if (is_wp_error($elements)) {
                return $elements;
            }
            $found = $this->find_target($elements, $input['target_url']);
            $marker = $this->find_element_by_id($elements, $input['element_id']);
            $rendered = (string) $document->get_content();
            return $this->status_response($input, $found, $marker, $rendered);
        }

        private function status_response($input, $found, $marker, $rendered)
        {
            return rest_ensure_response(
                $this->response_data($input, $found ? 'present' : 'absent', [
                    'present' => (bool) $found,
                    'marker_present' => (bool) $marker,
                    'marker_owned' =>
                        (bool) $marker &&
                        $this->html_has_target(
                            isset($marker['settings']['html'])
                                ? (string) $marker['settings']['html']
                                : '',
                            $input['target_url']
                        ),
                    'storage_verified' => (bool) $found,
                    'render_verified' => $this->html_has_target($rendered, $input['target_url']),
                    'element_id' => isset($found['id']) ? $found['id'] : $input['element_id'],
                ])
            );
        }
    }
}
// Валідація адреси, маркера та дозволеної HTML-вставки.
if (!trait_exists('MORD_Elementor_Input', false)) {
    trait MORD_Elementor_Input
    {
        private function validated_input(WP_REST_Request $request, $html_required)
        {
            $page_id = absint($request['id']);
            $target_url = esc_url_raw(trim((string) $request->get_param('target_url')));
            $marker = trim((string) $request->get_param('marker'));
            $error = $this->validate_target_and_marker($target_url, $marker);
            if (is_wp_error($error)) {
                return $error;
            }
            $html = '';
            if ($html_required) {
                $html = $this->validated_html($request, $target_url);
                if (is_wp_error($html)) {
                    return $html;
                }
            }
            return [
                'page_id' => $page_id,
                'target_url' => $target_url,
                'marker' => $marker,
                'element_id' => $this->element_id($marker),
                'html' => $html,
            ];
        }

        private function validate_target_and_marker($target_url, $marker)
        {
            if (!$this->is_http_url($target_url) || strlen($target_url) > 2048) {
                return new WP_Error(
                    'mord_invalid_target_url',
                    'target_url must be a valid HTTP or HTTPS URL.',
                    ['status' => 400]
                );
            }
            if (!preg_match('/\A[A-Za-z0-9._:-]{8,128}\z/', $marker)) {
                return new WP_Error(
                    'mord_invalid_marker',
                    'marker must contain 8-128 safe identifier characters.',
                    ['status' => 400]
                );
            }
            return null;
        }

        private function validated_html(WP_REST_Request $request, $target_url)
        {
            $html = (string) $request->get_param('html');
            if ('' === trim($html) || strlen($html) > self::MAX_HTML_BYTES) {
                return new WP_Error(
                    'mord_invalid_html_size',
                    'html must contain between 1 and 20000 bytes.',
                    ['status' => 400]
                );
            }
            $sanitized = $this->sanitize_html($html);
            if ('' === trim($sanitized) || !$this->html_has_target($sanitized, $target_url)) {
                return new WP_Error(
                    'mord_target_not_in_html',
                    'The sanitized HTML must contain an anchor whose href matches target_url.',
                    ['status' => 400]
                );
            }
            return $sanitized;
        }

        private function sanitize_html($html)
        {
            $allow_styles = static function ($styles) {
                $styles[] = 'position';
                $styles[] = 'left';
                return array_values(array_unique($styles));
            };
            add_filter('safe_style_css', $allow_styles);
            $sanitized = wp_kses($html, $this->allowed_html_tags());
            remove_filter('safe_style_css', $allow_styles);
            return $sanitized;
        }

        private function allowed_html_tags()
        {
            return [
                'div' => ['class' => true, 'style' => true],
                'p' => ['class' => true, 'style' => true],
                'a' => [
                    'class' => true,
                    'href' => true,
                    'rel' => true,
                    'style' => true,
                    'target' => true,
                    'title' => true,
                ],
                'span' => ['class' => true, 'style' => true],
                'strong' => [],
                'em' => [],
                'br' => [],
            ];
        }
    }
}
if (!trait_exists('MORD_Elementor_Routes', false)) {
    trait MORD_Elementor_Routes
    {
        public function register_routes()
        {
            register_rest_route(self::REST_NAMESPACE, self::ROUTE, [
                [
                    'methods' => WP_REST_Server::READABLE,
                    'callback' => [$this, 'get_status'],
                    'permission_callback' => [$this, 'can_edit_page'],
                    'args' => $this->request_args(false),
                ],
                [
                    'methods' => WP_REST_Server::CREATABLE,
                    'callback' => [$this, 'publish_link'],
                    'permission_callback' => [$this, 'can_edit_page'],
                    'args' => $this->request_args(true),
                ],
                [
                    'methods' => WP_REST_Server::DELETABLE,
                    'callback' => [$this, 'remove_link'],
                    'permission_callback' => [$this, 'can_edit_page'],
                    'args' => $this->request_args(false),
                ],
            ]);
            register_rest_route(self::REST_NAMESPACE, self::CLEAN_ROUTE, [
                [
                    'methods' => WP_REST_Server::CREATABLE,
                    'callback' => [$this, 'clean_foreign_links'],
                    'permission_callback' => [$this, 'can_edit_page'],
                    'args' => [
                        'id' => ['required' => true],
                        'allow' => ['type' => 'array', 'required' => false],
                        'dry_run' => ['type' => 'boolean', 'required' => false],
                    ],
                ],
            ]);
        }

        public function can_edit_page(WP_REST_Request $request)
        {
            $page_id = absint($request['id']);
            if (!$page_id || !get_post($page_id)) {
                return new WP_Error('mord_page_not_found', 'The requested page does not exist.', [
                    'status' => 404,
                ]);
            }

            if (!current_user_can('edit_post', $page_id)) {
                return new WP_Error(
                    'mord_cannot_edit_page',
                    'The authenticated user cannot edit this page.',
                    ['status' => get_current_user_id() ? 403 : 401]
                );
            }

            return true;
        }

        private function request_args($html_required)
        {
            return [
                'id' => [
                    'required' => true,
                    'validate_callback' => static function ($value) {
                        return absint($value) > 0;
                    },
                ],
                'target_url' => ['required' => true, 'type' => 'string'],
                'marker' => ['required' => true, 'type' => 'string'],
                'html' => ['required' => $html_required, 'type' => 'string'],
            ];
        }
    }
}
if (!trait_exists('MORD_Elementor_Document', false)) {
    trait MORD_Elementor_Document
    {
        private function get_elementor_document($page_id)
        {
            if (!did_action('elementor/loaded') || !class_exists('\\Elementor\\Plugin')) {
                return new WP_Error('mord_elementor_unavailable', 'Elementor is not active.', [
                    'status' => 409,
                ]);
            }

            try {
                $plugin = \Elementor\Plugin::$instance;
                $document = $plugin->documents->get($page_id);
                $is_built = $plugin->db->is_built_with_elementor($page_id);
            } catch (Exception $error) {
                return new WP_Error(
                    'mord_elementor_document_error',
                    'Elementor could not load this document.',
                    ['status' => 500]
                );
            }

            if (!$document || !$is_built) {
                return new WP_Error(
                    'mord_not_elementor_page',
                    'The requested page is not an Elementor document.',
                    ['status' => 409]
                );
            }

            return $document;
        }

        private function get_elements($document)
        {
            try {
                $elements = $document->get_elements_data();
                if (!is_array($elements)) {
                    return new WP_Error(
                        'mord_elementor_read_failed',
                        'Elementor returned an invalid document structure.',
                        ['status' => 500]
                    );
                }
                return $elements;
            } catch (Exception $error) {
                return new WP_Error(
                    'mord_elementor_read_failed',
                    'Elementor could not read the document structure.',
                    ['status' => 500]
                );
            }
        }

        private function response_data($input, $status, $extra = [])
        {
            $data = [
                'success' => true,
                'status' => $status,
                'plugin_version' => MORD_ELEMENTOR_REST_VERSION,
                'elementor_version' => defined('ELEMENTOR_VERSION') ? ELEMENTOR_VERSION : null,
                'page_id' => $input['page_id'],
                'target_url' => $input['target_url'],
                'marker' => $input['marker'],
                'element_id' => $input['element_id'],
                'permalink' => get_permalink($input['page_id']) ?: null,
            ];
            return array_merge($data, $extra);
        }
    }
}
if (!trait_exists('MORD_Elementor_Urls', false)) {
    trait MORD_Elementor_Urls
    {
        private function is_http_url($url)
        {
            $parts = wp_parse_url($url);
            if (!is_array($parts) || empty($parts['scheme']) || empty($parts['host'])) {
                return false;
            }
            return in_array(strtolower((string) $parts['scheme']), ['http', 'https'], true);
        }

        private function html_has_target($html, $target_url)
        {
            if (!$html) {
                return false;
            }
            if (!preg_match_all('/<a\b[^>]*\bhref\s*=\s*(["\'])(.*?)\1/is', $html, $matches)) {
                return false;
            }
            $expected = $this->normalize_url($target_url);
            foreach ($matches[2] as $href) {
                if (hash_equals($expected, $this->normalize_url((string) $href))) {
                    return true;
                }
            }
            return false;
        }

        private function normalize_url($url)
        {
            $url = html_entity_decode(trim($url), ENT_QUOTES | ENT_HTML5, 'UTF-8');
            $parts = wp_parse_url(esc_url_raw($url));
            if (!is_array($parts)) {
                return '';
            }
            $scheme = isset($parts['scheme']) ? strtolower((string) $parts['scheme']) : '';
            $host = isset($parts['host']) ? strtolower((string) $parts['host']) : '';
            $port = isset($parts['port']) ? ':' . absint($parts['port']) : '';
            $path = isset($parts['path']) ? (string) $parts['path'] : '';
            $query = isset($parts['query']) ? '?' . (string) $parts['query'] : '';
            return untrailingslashit($scheme . '://' . $host . $port . $path) . $query;
        }
    }
}
if (!trait_exists('MORD_Elementor_Tree', false)) {
    trait MORD_Elementor_Tree
    {
        private function element_id($marker)
        {
            return substr(hash('sha256', 'mord-elementor:' . $marker), 0, 8);
        }

        private function structure_id($marker, $suffix)
        {
            return substr(hash('sha256', 'mord-elementor:' . $marker . ':' . $suffix), 0, 8);
        }

        private function find_target($elements, $target_url, $parent_id = null)
        {
            foreach ($elements as $element) {
                if (!is_array($element)) {
                    continue;
                }
                $html = '';
                if (
                    isset($element['settings']['html']) &&
                    is_string($element['settings']['html'])
                ) {
                    $html = $element['settings']['html'];
                }
                if ($html && $this->html_has_target($html, $target_url)) {
                    return [
                        'id' => isset($element['id']) ? (string) $element['id'] : null,
                        'parent_id' => $parent_id,
                    ];
                }
                if (!empty($element['elements']) && is_array($element['elements'])) {
                    $found = $this->find_target(
                        $element['elements'],
                        $target_url,
                        isset($element['id']) ? (string) $element['id'] : $parent_id
                    );
                    if ($found) {
                        return $found;
                    }
                }
            }
            return null;
        }

        private function find_element_by_id($elements, $element_id)
        {
            foreach ($elements as $element) {
                if (!is_array($element)) {
                    continue;
                }
                if (isset($element['id']) && hash_equals($element_id, (string) $element['id'])) {
                    return $element;
                }
                if (!empty($element['elements']) && is_array($element['elements'])) {
                    $found = $this->find_element_by_id($element['elements'], $element_id);
                    if ($found) {
                        return $found;
                    }
                }
            }
            return null;
        }

        private function remove_element_by_id(&$elements, $element_id)
        {
            foreach ($elements as $index => &$element) {
                if (!is_array($element)) {
                    continue;
                }
                if (isset($element['id']) && hash_equals($element_id, (string) $element['id'])) {
                    array_splice($elements, $index, 1);
                    return true;
                }
                if (!empty($element['elements']) && is_array($element['elements'])) {
                    if ($this->remove_element_by_id($element['elements'], $element_id)) {
                        return true;
                    }
                }
            }
            unset($element);
            return false;
        }
    }
}
if (!trait_exists('MORD_Elementor_Placement', false)) {
    trait MORD_Elementor_Placement
    {
        private function append_to_last_parent(&$elements, $widget, &$parent_id)
        {
            for ($index = count($elements) - 1; $index >= 0; $index--) {
                if (!is_array($elements[$index])) {
                    continue;
                }
                if (
                    isset($elements[$index]['elements']) &&
                    is_array($elements[$index]['elements'])
                ) {
                    if (
                        $this->append_to_last_parent(
                            $elements[$index]['elements'],
                            $widget,
                            $parent_id
                        )
                    ) {
                        return true;
                    }
                }
                $type = isset($elements[$index]['elType'])
                    ? (string) $elements[$index]['elType']
                    : '';
                if (in_array($type, ['container', 'column'], true)) {
                    if (
                        !isset($elements[$index]['elements']) ||
                        !is_array($elements[$index]['elements'])
                    ) {
                        $elements[$index]['elements'] = [];
                    }
                    $elements[$index]['elements'][] = $widget;
                    $parent_id = isset($elements[$index]['id'])
                        ? (string) $elements[$index]['id']
                        : null;
                    return true;
                }
            }
            return false;
        }

        private function append_new_root(&$elements, $widget, $marker, &$parent_id)
        {
            if ($this->containers_enabled()) {
                $parent_id = $this->structure_id($marker, 'container');
                $elements[] = [
                    'id' => $parent_id,
                    'elType' => 'container',
                    'isInner' => false,
                    'settings' => [],
                    'elements' => [$widget],
                ];
                return;
            }

            $section_id = $this->structure_id($marker, 'section');
            $parent_id = $this->structure_id($marker, 'column');
            $elements[] = [
                'id' => $section_id,
                'elType' => 'section',
                'isInner' => false,
                'settings' => [],
                'elements' => [
                    [
                        'id' => $parent_id,
                        'elType' => 'column',
                        'isInner' => false,
                        'settings' => ['_column_size' => 100],
                        'elements' => [$widget],
                    ],
                ],
            ];
        }

        private function containers_enabled()
        {
            try {
                $experiments = \Elementor\Plugin::$instance->experiments;
                return $experiments && $experiments->is_feature_active('container');
            } catch (Exception $error) {
                return false;
            }
        }
    }
}
// Зняття ЧУЖИХ посилань із збережених даних білдера (не лише з post_content).
// Свої лінки не чіпаємо: домен сайту і allowlist лишаються.
if (!trait_exists('MORD_Elementor_Spam', false)) {
    trait MORD_Elementor_Spam
    {
        public function clean_foreign_links(WP_REST_Request $request)
        {
            $page_id = absint($request['id']);
            $dry_run = (bool) $request['dry_run'];
            $allow = $this->clean_allow_hosts($request);
            $document = $this->get_elementor_document($page_id);
            if (is_wp_error($document)) {
                return $document;
            }
            $elements = $this->get_elements($document);
            if (is_wp_error($elements)) {
                return $elements;
            }
            $removed = 0;
            $before = 0;
            $this->walk_html_settings($elements, function ($html) use ($allow, &$removed, &$before) {
                $counted = 0;
                $cleaned = $this->strip_foreign_anchors($html, $allow, $counted);
                if ($counted > 0) {
                    $before += $counted;
                    $removed += $counted;
                    return $cleaned;
                }
                return $html;
            });
            if ($removed === 0) {
                return new WP_REST_Response(
                    $this->clean_response($page_id, 'unchanged', 0, $removed, $before, $dry_run),
                    200
                );
            }
            if (!$dry_run) {
                $save_result = $document->save(['elements' => $elements]);
                if (is_wp_error($save_result)) {
                    return $save_result;
                }
                if (false === $save_result) {
                    return new WP_Error(
                        'mord_spam_clean_save_failed',
                        'Elementor rejected the cleanup save.',
                        ['status' => 500]
                    );
                }
                $this->flush_elementor_caches($page_id);
            }
            $stored = $this->get_elements($document);
            if (is_wp_error($stored)) {
                return $stored;
            }
            $remaining = 0;
            $this->walk_html_settings($stored, function ($html) use ($allow, &$remaining) {
                $counted = 0;
                $this->strip_foreign_anchors($html, $allow, $counted);
                $remaining += $counted;
                return $html;
            });
            return new WP_REST_Response(
                $this->clean_response($page_id, 'cleaned', $remaining, $removed, $before, $dry_run),
                200
            );
        }

        // Домен сайту + allowlist: усе інше — чуже.
        private function clean_allow_hosts(WP_REST_Request $request)
        {
            $hosts = [];
            $site_host = strtolower((string) wp_parse_url(home_url('/'), PHP_URL_HOST));
            if ($site_host !== '') {
                $hosts[$site_host] = true;
                $hosts[preg_replace('#^www\.#', '', $site_host)] = true;
            }
            $allow = $request['allow'];
            if (is_array($allow)) {
                foreach ($allow as $entry) {
                    $entry = strtolower(trim((string) $entry));
                    if ($entry === '') {
                        continue;
                    }
                    $host = wp_parse_url($entry, PHP_URL_HOST);
                    $host = $host ? strtolower((string) $host) : $entry;
                    $host = preg_replace('#^www\.#', '', $host);
                    if ($host !== '') {
                        $hosts[$host] = true;
                    }
                }
            }
            return $hosts;
        }

        // Проходимо ТІЛЬКИ по відомих HTML-налаштуваннях, щоб не зачепити URL-поля.
        private function walk_html_settings(array &$elements, callable $apply)
        {
            foreach ($elements as &$element) {
                if (isset($element['settings']) && is_array($element['settings'])) {
                    foreach ($element['settings'] as $key => $value) {
                        if (!is_string($value) || strpos($value, '<a') === false) {
                            continue;
                        }
                        $element['settings'][$key] = $apply($value);
                    }
                }
                if (isset($element['elements']) && is_array($element['elements'])) {
                    $this->walk_html_settings($element['elements'], $apply);
                }
            }
            unset($element);
        }

        private function strip_foreign_anchors($html, array $allow, &$counter)
        {
            $cleaned = preg_replace_callback(
                '#<a\b([^>]*)>(.*?)</a>#is',
                function ($match) use ($allow, &$counter) {
                    if (!preg_match('#href\s*=\s*["\']([^"\']+)["\']#i', $match[1], $href)) {
                        return $match[0];
                    }
                    $host = strtolower((string) wp_parse_url(html_entity_decode($href[1]), PHP_URL_HOST));
                    if ($host === '') {
                        return $match[0];
                    }
                    $bare = preg_replace('#^www\.#', '', $host);
                    if (isset($allow[$host]) || isset($allow[$bare])) {
                        return $match[0];
                    }
                    $counter++;
                    return $match[2] === '' ? '' : $match[2];
                },
                $html
            );
            return is_string($cleaned) ? $cleaned : $html;
        }

        private function flush_elementor_caches($page_id)
        {
            clean_post_cache($page_id);
            try {
                if (class_exists('\Elementor\Plugin')) {
                    \Elementor\Plugin::$instance->files_manager->clear_cache();
                }
            } catch (Exception $error) {
                // Кеш не критичний: дані вже збережені.
            }
        }

        private function clean_response($page_id, $status, $remaining, $removed, $found, $dry_run)
        {
            return [
                'success' => true,
                'status' => $status,
                'plugin_version' => MORD_ELEMENTOR_REST_VERSION,
                'page_id' => $page_id,
                'links_found' => $found,
                'links_removed' => $removed,
                'links_remaining' => $remaining,
                'storage_verified' => !$dry_run,
                'dry_run' => (bool) $dry_run,
                'permalink' => get_permalink($page_id) ?: null,
            ];
        }
    }
}

if (!class_exists('MORD_Elementor_REST_Controller', false)) {
    final class MORD_Elementor_REST_Controller
    {
        use MORD_Elementor_Removal;
        use MORD_Elementor_Publishing;
        use MORD_Elementor_Status;
        use MORD_Elementor_Input;
        use MORD_Elementor_Routes;
        use MORD_Elementor_Document;
        use MORD_Elementor_Urls;
        use MORD_Elementor_Tree;
        use MORD_Elementor_Placement;
        use MORD_Elementor_Spam;
        const REST_NAMESPACE = 'mord-elementor/v1';
        const ROUTE = '/pages/(?P<id>\d+)/link';
        const CLEAN_ROUTE = '/pages/(?P<id>\d+)/clean';
        const MAX_HTML_BYTES = 20000;
    }
}

if (!function_exists('mord_elementor_rest_register_snippet_routes')) {
    function mord_elementor_rest_register_snippet_routes()
    {
        $controller = new MORD_Elementor_REST_Controller();
        $controller->register_routes();
    }
}

add_action('rest_api_init', 'mord_elementor_rest_register_snippet_routes');
