# Kobo Metadata

Metadata plugin for Calibre.

Features:
- Can grab title, author, synopsis, publisher, published date, series, and tags
- Can fetch high res cover art
- Blacklist tags / terms in the title

Installing:
- Preferences > Advanced > Plugins > Load Plugin fromm File > Select the zip
- Configure in Preferences > Sharing > Metadata Download > Select Kobo Metadata > Configure Selected Source

To fetch the metadata of multiple books at once, select some books, right click > Edit Metadata > Download Metadata and Covers. Note that this will pick the first match.

## Troubleshooting
- If the first match is not correct, try turning the option "Number of matches to fetch" in the plugin configuration higher and try to fetch metadata with the "Download metadata" button in the individual metadata editor. This will allow you to select from n number of possible matches.
- If you are having trouble matching a series, check what it is called on the Kobo store and try matching the titles.
- If you know what the correct match should be, try filling in the isbn in the Identifiers field with the format `isbn:xxxxxxxxxxxxx`. The plugin will then perform the metadata search with that isbn.
- If you are getting 503 errors, wait and try again the next day. This is probably cloudflare bot detection triggering and it has some kind of lockout mechanism to it.

## Used Open Source Software
This uses the following open source software:
- [cloudscraper](https://github.com/VeNoMouS/cloudscraper) ([MIT License](https://github.com/VeNoMouS/cloudscraper/blob/master/LICENSE))
- [requests](https://github.com/psf/requests) ([Apache 2.0 License](https://github.com/psf/requests/blob/main/LICENSE))
- [urllib3](https://github.com/urllib3/urllib3) ([MIT License](https://github.com/urllib3/urllib3/blob/main/LICENSE.txt))
- [idna](https://github.com/kjd/idna) ([BSD-3 License](https://github.com/kjd/idna/blob/master/LICENSE.md))

## Camoufox fork

This branch adapts [dunhill's patch on issue #19](https://github.com/NotSimone/Kobo-Metadata/issues/19) for 1.14.0. On calibre 9.17 or newer it uses calibre's recipe Browser for Kobo pages; on older versions or with the option disabled it uses the existing HTTP client. Each operation closes its browser. A challenge or request failure ends the lookup; no further search is attempted. An ISBN lookup accepts only a product page reporting that ISBN, including for covers. The country and language settings remain configurable.

Calibre 9.19.0 on macOS ARM64 was tested. Browser startup and an in-flight browser call are controlled by calibre and cannot be interrupted immediately by the plugin; the timeout bounds successive requests but is not a hard wall-clock deadline. Browser installation may be required on first use. Kobo can change its pages, deny access, return incomplete metadata, or provide a small original cover. The resize option can request a larger CDN image but may upscale it. With resize disabled the existing original URL is used.

### Build and install

From the repository root, run `./build.sh`; install `dist/Kobo Metadata.zip` through Preferences → Plugins → Load plugin from file, then restart calibre. Existing preferences are retained. To test, install into an isolated Calibre configuration and run `calibre-debug tests/test_kobo.py` with `CALIBRE_CONFIG_DIRECTORY` pointing at that configuration. To roll back, reinstall the previously saved plugin ZIP and restore the saved configuration, then restart calibre.

### Test report (28 November 2026)

On calibre 9.19.0, Kobo UK English, ISBN 9781448156061 returned Cockroaches, Jo Nesbo and Don Bartlett, Random House, Harry Hole #2, with the exact ISBN in 9.50 seconds. A title/author lookup returned the same edition in 4.83 seconds. A direct Kobo-only cover operation took 6.0 seconds and downloaded the original Kobo CDN JPEG at 366 × 561 pixels (42,959 bytes); this does not meet the high-resolution goal. The expected publisher attribution Vintage Digital was not present in the returned Kobo metadata. Five isolated checks covered invalid ISBN, mismatched edition, challenge, cancellation before request, and expired deadline. A live search for 9780000000002 returned actual Kobo products with that ISBN, so it did not establish a nonexistent-ISBN case. After the live tests no Camoufox process from the recipe browser remained. These results do not establish a hard timeout during startup or cancellation of an in-flight request.
