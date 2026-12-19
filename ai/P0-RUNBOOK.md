# AI visibility P0 (approved by the user 19 Dec 2026, "go P0")

Site root over FTP = the WordPress root (where wp-config.php is). Credentials: .notapetbottle-site.env.

1. Homepage title/meta (page 10, URL https://www.notapetbottle.com/)
   - Live title is "Biodegradable Water Bottle Price in India Explained" (a post-style title), although it was set correctly on 17 Dec. No published post has that title.
   - First find the cause, read-only: download wp-content/plugins/dbs-seo-connector/ and see how /dbs-seo/v1/apply stores title/meta for the front page; list wp-content/plugins and mu-plugins and flag anything not in client-profile memory (watch for seo-lite-assistant or other malware coming back); check files modified in the last 3 days under wp-content.
   - Fix: POST /wp-json/dbs-seo/v1/apply {url:"https://www.notapetbottle.com/", field:"title", value:"Eco-Friendly Bottled Water in PLA Bottles for Businesses | Not A PET Bottle"} and field "meta" value "Drinking and mineral water in industrially compostable NPB-PLA™ bottles with 0% PET, labelled for hotels, weddings, offices and private-label brands. Pan-India delivery."
   - Verify <title>, meta description and og:title on the live home page (add ?nc=<time>).
2. llms.txt: upload ai/llms.txt to the site root as llms.txt (back up nothing needed: currently served by Rank Math, no physical file). Verify https://www.notapetbottle.com/llms.txt returns the new text.
3. Schema: upload ai/napb-schema.php to wp-content/mu-plugins/napb-schema.php. Then use the HFCM tool (hfcm/action.json flow / napb/v1/hfcm REST) to find the site-wide snippet whose JSON-LD has "@id": "https://www.notapetbottle.com/#organization" with the Vegas Mall address, back it up, and deactivate or empty it (that whole snippet is the duplicate Organization/WebSite/WebPage graph). Verify on /, /white-label-water/, /hotels-restaurants/, /weddings-events/, /corporate-water-supply/, /our-products/ and one blog post: exactly one Organization node (@id #organization, name "Not A PET Bottle"), no "#person" left, buyer pages show Service instead of Article, every JSON-LD block parses, pages return 200. If anything breaks, delete the mu-plugin and restore the snippet.
4. IndexNow: upload ai/<key>.txt to the site root, confirm it serves the key, then POST ai/indexnow.json to https://api.indexnow.org/indexnow (Content-Type: application/json). Report the HTTP status (200/202 = accepted).
Report back: cause of the home title, before/after of each item, and anything unexpected.
