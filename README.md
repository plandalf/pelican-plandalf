# Plandalf for Pelican

Add a Buy button, an inline Checkout or a Deadline timer to articles and pages. Sellers need a [Plandalf account](https://plandalf.com). Free for your first $2k in sales.

Setup guide with screenshots: https://plandalf.com/docs/frameworks/pelican

## Install

Tested with Pelican 4.12.0 and Python 3.12.13. In the site environment run

```sh
python -m pip install https://github.com/plandalf/pelican-plandalf/releases/download/v1.0.0/pelican_plandalf-1.0.0-py3-none-any.whl
pelican-plugins
```

Keep PLUGINS unset for discovery. If you maintain an explicit list, add "pelican.plugins.plandalf". Install Markdown for Markdown content. Remove any separate SDK tag. Optional pelicanconf.py defaults follow.

```python
PLANDALF_HOST = "admin.plandalf.dev"
PLANDALF_MODE = "live"
PLANDALF_LOAD_ON_EVERY_PAGE = False
```

## Use

Give each tag its own paragraph with blank lines around it. Use single backticks in Markdown.

```markdown
`plandalf-buy course label="Buy now" frame=modal size=standard align=center css="btn primary" timer=spring`

`plandalf-checkout https://shop.plandalf.dev/c/course mode=test`

`plandalf-timer spring frame=inline`
```

Use double backticks in reStructuredText.

```rst
``plandalf-buy course label="Buy now"``

``plandalf-checkout course``

``plandalf-timer spring``
```

- Buy button opens a Checkout. Inline Checkout displays it in the page. Checkout link accepts a slug or the final path segment of a pasted HTTP or HTTPS link.
- Deadline timer shows the time remaining. Use the Timer slug after plandalf-timer or in the button's optional timer setting. Deadline timers need your shop's own host ending in .plandalf.dev. Enter the hostname alone.
- Button text (label) defaults to Buy now. CSS class (css) defaults to plandalf-button. Alignment (align) accepts left, center or right.
- Opens as (frame on a button) accepts modal (Centred box), slideout (Panel from the side), bottom (Sheet from the bottom) or fullscreen (Full screen).
- Checkout size (size) accepts standard, compact, wide or fullscreen.
- Shows as (frame on a timer) accepts inline (In the page), bar (Floating bar) or banner (Strip at the top of the page).
- Mode (mode) accepts live or test. Leave out for the site default. For Test, add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account; without both the checkout is live even when you choose Test.

Use letters A-Z or a-z, digits, underscores or hyphens in slugs. Invalid tags stop the build with the file name. Clear cached content and rebuild after changing settings. Automatic summaries and feeds omit the controls. Keep explicit summary text plain.

The browser loads Plandalf's script at https://<host>/js/plandalf-sdk.js asynchronously once per HTML page with an element or on every HTML page if enabled. It can request Checkout and timer data from Plandalf. No API key or build-time Plandalf requests. See [content security policy](https://plandalf.com/docs/help/troubleshooting#csp).

To remove, delete tags and any explicit plugin entry, run `python -m pip uninstall pelican-plandalf` and rebuild without caches. Remaining tags display as code.

Run `python -m unittest discover -s pelican/plugins` from the source directory with Pelican installed. MIT licence.
