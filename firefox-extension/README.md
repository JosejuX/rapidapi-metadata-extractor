# Web Metadata & Security Inspector (Firefox extension)

One-click HTTP security headers audit for the page you're currently viewing, powered by the free, no-signup [`/tools/api/security-check`](https://webmetadataextractor.com/security-headers-checker) endpoint (same backend as the [Security Headers Checker](https://webmetadataextractor.com/security-headers-checker) tool and the [security-headers-audit-action](https://github.com/JosejuX/security-headers-audit-action) GitHub Action).

Click the toolbar icon and it automatically audits the active tab's URL — grades HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, and Permissions-Policy, with an overall 0-100 score.

## Load locally for testing

1. Open `about:debugging#/runtime/this-firefox` in Firefox.
2. Click **Load Temporary Add-on…**.
3. Select `manifest.json` in this folder.
4. Click the toolbar icon on any `http(s)://` page.

The temporary install is removed when Firefox restarts — reload it from the same page to test again.

## Permissions

- `activeTab` — read the URL of the tab only when you click the toolbar icon. No background access, no browsing history.
- `host_permissions` for `webmetadataextractor.com` — to call the free audit endpoint.

No other page data is read or sent anywhere else.

## Publishing to addons.mozilla.org

Package as a zip of this folder's contents (not the folder itself) and submit at [addons.mozilla.org/developers](https://addons.mozilla.org/developers/) — free, no publishing fee (unlike the Chrome Web Store's one-time $5 developer registration).

```bash
cd firefox-extension
zip -r ../web-metadata-security-inspector.zip . -x "README.md"
```
