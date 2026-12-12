# E-commerce Seasonal Catalog Enrichment – a Claude plugin

[![Downloads](https://img.shields.io/github/downloads/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment/total?label=downloads)](https://github.com/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment/releases)
[![Stars](https://img.shields.io/github/stars/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment?style=flat)](https://github.com/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment/stargazers)
[![Views](https://hits.sh/github.com/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment.svg?label=views)](https://hits.sh/github.com/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Keeps your product listings ready for every season, festival and sale – on any marketplace, in any country – and never changes anything without your approval.**

Built by [Kashish Gangesaria](https://kashish11-lgtm.github.io/), a category manager with 6+ years in e-commerce and quick commerce, out of a real problem: seasonal moments (Ramadan, Eid, Diwali, White Friday, back to school, National Day…) drive huge search demand, but keeping hundreds of listings' titles, descriptions and bullets in step with them by hand never happens on time.

## What it does

| | |
|---|---|
| **Researches every morning** | This week's holidays, festivals, shopping events and weather for each store's own country; live platform campaigns for your product types; what shoppers are actually searching (platform search suggestions, same-country competitors, Google). |
| **Proposes listing improvements** | Seasonal phrases added to titles, descriptions and bullets, empty fields filled (e.g. a missing Arabic title), expired seasonal text removed – written like the top listings for that product. |
| **Asks you first** | Everything lands in a simple 3-tab approval sheet (Approve today · Done · Notes) and a daily email with the link. You set Approve / Reject, your name and the date. |
| **Applies only what you approved** | In your signed-in seller portal: rollback copy first, change only the approved field, reload and verify, log every change. |
| **Finds new SKUs and brands** | New listings are flagged at the top of the next morning's sheet; approve them and they join the daily research. |

Works for **sellers, brand managers, category managers and agencies**, on **any platform** (Amazon, Flipkart, Shopee, Lazada, Trendyol, Mercado Libre, Zepto, Blinkit, talabat, Careem, your own Shopify site…) and **any country** – research is always local to each store's country and language.

## What it never does

- Change images, prices, stock or offers.
- Change product facts – size, weight, material, colour, pack count, specs stay exactly as they are. A built-in integrity check ([rules](skills/seasonal-catalog-enrichment/references/content-integrity.md)) blocks any proposal that adds or alters a number, colour, material or claim word ("best", "No.1", "guaranteed"…).
- Go live without a named approval.
- Type passwords or OTPs, answer tax/legal/account pop-ups, or switch to an account or project you didn't name.

## How it runs

1. **Set up once (~20 min, on your computer):** say which platforms, countries and channels you sell on; give SKU IDs (or brands / product types); choose how sheets and emails are split (one for everything, or per brand, product type or store), who gets them, and what time.
2. **Every morning (cloud – laptop can be off):** research → new proposals in your sheet → email with the link.
3. **During the day (laptop on, browser signed in):** approved changes applied and verified; new SKUs/brands discovered.

## Where your data goes

The plugin has no server or database of its own, and its author never receives your data. It only works inside your own accounts:

- **Your seller or brand portals** (any platform you name): it reads your listings and, after a named approval, updates their text.
- **Your approval sheet**: proposals, approvals and the change log are kept in a sheet you own.
- **Your email**: the daily summary and approval link go to the recipients you choose. Their names and email addresses are saved in your sheet and your scheduled tasks.
- **Public websites**: it reads public pages (marketplaces, competitors, Google search) to research seasons and search demand; it sends them only search terms, never your data.

## Install

**Claude Code**
```
/plugin marketplace add kashish11-lgtm/ecommerce-seasonal-catalog-enrichment
/plugin install ecommerce-seasonal-catalog-enrichment@ecommerce-seasonal-catalog-enrichment
```

**Claude desktop app** – download `ecommerce-seasonal-catalog-enrichment.zip` from the [latest release](https://github.com/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment/releases/latest) and add it as a plugin (Settings → Plugins / Customize → upload), or unzip it into your plugins folder.

Then just say: *"Set up seasonal content for my brands"* or run `/seasonal-catalog-enrichment`.

Needs: Claude with browser access (Claude in Chrome or the built-in browser) to read and edit your seller portal, and scheduled tasks for the daily loop.

## What's inside

```
.claude-plugin/           plugin + marketplace manifests
skills/seasonal-catalog-enrichment/
  SKILL.md                setup flow and daily loop
  references/             daily operations, research playbook, channel profiles,
                          content-integrity rules, approval system
agents/
  channel-enrichment-agent.md   one agent per platform × country
```

## Need help?

Questions about setting it up or getting more out of it? Visit my website to get in touch or book a call with me: **[kashish11-lgtm.github.io](https://kashish11-lgtm.github.io/)**

## Using it? Tell me!

If you use this plugin, please ⭐ the repo and [say hello here](https://github.com/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment/issues/new?template=i-am-using-this.md) – which platform and country, and what you'd improve. Bugs and ideas for new platforms are welcome as [issues](https://github.com/kashish11-lgtm/ecommerce-seasonal-catalog-enrichment/issues).

## Disclaimer

Independent open-source project. Not affiliated with or endorsed by Anthropic, Amazon, Flipkart or any other platform named here; platform names are used only to describe where the plugin can work. You are responsible for following each platform's seller policies. Provided as-is under the [MIT License](LICENSE).
