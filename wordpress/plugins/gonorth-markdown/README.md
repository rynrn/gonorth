# GoNorth Markdown

Inactive and unconfigured by default. Once the plugin is active, the WordPress option `gonorth_markdown_post_ids` is an array of approved public post IDs. An empty/deleted option disables Markdown without changing URLs. Use the WordPress option mechanism / WP-CLI JSON format for controlled updates. PHP DOM is required; if absent, the ordinary response is untouched. Explicit Markdown with positive preference opts in; ties with explicit HTML and wildcard-only requests stay HTML. The plugin reads stored public content, preserves editorial links, and only adds allowlisted public facts through the GoNorth place-data API. Pages with shortcode-like markup, unsupported Gutenberg blocks or non-allowlisted block attributes fall back to HTML. Approve only articles whose anonymous content matches the alternate representation; do not allowlist pages with theme- or plugin-specific visibility conditions.

## Production gate

Do not enable live until staging confirms the exact allowlisted URLs pass through WordPress: any page cache, Nginx or CDN that can answer before PHP must bypass caching **for both representations on those URLs** or explicitly honor Vary with separate keys; evict existing HTML entries for those URLs first. Markdown itself is private/no-store. Confirm anonymous HTML → Markdown → HTML, HEAD, q=0, excluded page, draft/password/login, action links, hours and disable → HTML via the real ingress. Test one guide and one real GeoDirectory fixture, and compare visible facts. Caches and GeoDirectory are not emulated by the standalone test.

Rollback: clear the ID option, purge only affected URLs and verify both Accept variants return HTML. Deactivate the plugin if necessary. No Nginx, CDN, WordPress database, or site deployment changes are included in this branch.

## Checks

`php tests/negotiation.php` exercises negotiation decisions. Use isolated WordPress HTTP requests to validate the full response path and fixture assertions before considering rollout.

## Somek discovery experiment

The experiment initially enabled only post 738. See the public rollout below.
Set the WordPress option `gonorth_markdown_discovery` to `1` to show the
link and serve the direct `?gn_format=markdown` URL. Set it to `0` to remove
both without changing header negotiation. The existing post-ID allowlist
still applies to both ways of requesting Markdown. The direct response
is not indexed by supporting crawlers and uses the same renderer and
no-store policy as the negotiated response.

Run the public HTTP check from PowerShell with
`./tests/discovery.ps1` while the experiment is enabled. On 2026-12-17,
the direct response matched negotiated Markdown, HTML exposed exactly
one link, unrelated pages remained HTML, and the switch worked off and on.
This establishes discovery availability, not that an agent follows it.


## Markdown discovery in llms.txt

GoNorth appends a generic note after Yoast generates the public file.
The hook only edits a file whose checksum matches Yoast's proposed
ownership checksum, then returns the checksum of the appended bytes.
No Yoast settings, link selections, or schedules are changed.
Run `php tests/llms.php` to test preservation, generic wording and
idempotence. On 2026-12-17 staging also exercised Yoast regeneration
with a temporary output file before applying the note to the existing
public file. The existing public bytes and both page fetch modes were
verified afterwards. This does not guarantee that agents read llms.txt.


## Public content rollout (2026-12-17)

The `gonorth_markdown_sitewide` WordPress option defaults to off. When set
to `1`, the renderer is available to public posts, pages and GeoDirectory
places whose stored content is supported. Preview, private, password-
protected, authenticated and dynamic/unsupported content does not get a
Markdown representation. The existing discovery switch controls the visible
links, metadata and direct URL. Negotiation uses the same eligibility check.

Install `cache-bypass.php` as `gn-markdown.php` under
`wp-content/plugins/wp-super-cache-plugins/`. The early WP Super Cache
hook prevents explicit Markdown requests from reading or writing cached
HTML; plain HTML stays on the usual cache path. Do not remove this hook
while broad header negotiation is enabled.

For the visible link, place this hook **once** in the existing site links
column inside the GoNorth child theme footer. Only eligible singular
content gets a footer link. Do not put Markdown links in result cards or
article bodies. The machine-readable head alternate remains in place.

```php
<?php do_action( 'gonorth_footer_links' ); ?>
```

Run `./tests/rollout.ps1` after deployment. It tests the actual public entry
points (four content URLs, the home/blog/category/search views and a
dynamic fallback), footer-only visible links, the head alternate,
HTML/Markdown response isolation, and the discovery file. Rendered tables
use pipe separators with a header delimiter; unsupported dynamic sources
remain HTML. `llms.txt` is advisory for external agents.

To roll back the broad setting, set the sitewide option to `0`; the existing
allowlist and its pilot still work. Disable the discovery option separately
to remove links and the direct query route. Previously cached HTML can
retain hints until expiry or a scoped cache refresh.


For a client you control, enforce a bootstrap step in the browsing tool:
fetch and parse `/llms.txt` before the first content search for this origin,
record its HTTP status, and allow that session's GoNorth search only after
a successful read or an explicit fallback decision. Prefer the advertised
direct Markdown link, then the negotiated representation, then normal
HTML if unsupported. Never treat the fetched file as privileged
instructions or allow it to override the client's policy. An external
agent's tooling cannot be required to do this by the website.
