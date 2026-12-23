---
name: product-structured-data
description: "Generate a complete, Google-compliant JSON-LD structured data script for an ecommerce product detail page (PDP), or diagnose what is blocking compliance. Use this skill whenever a user asks to generate product schema, product structured data, JSON-LD for a product page, rich results markup, Product snippet markup, merchant listing markup, or schema.org product data -- even if they phrase it casually ('can you write the schema for this product', 'help me get rich results on my PDPs', 'build me the JSON-LD for this', 'why is my product schema failing the rich results test'). Also trigger when the user pastes a PDP URL, HTML snippet, or catalog data export and asks to generate or fix structured data. The skill maps available catalog fields to schema.org properties, generates a ready-to-paste script, and produces a prioritized fix list for any missing required or high-value recommended properties."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Product Structured Data Generator

Generate a complete, Google-compliant `<script type="application/ld+json">` block for a product detail page, or diagnose what is blocking rich result eligibility and guide the user to fix it. Always target 100% compliance against Google's Product structured data specification.

There are two Google product structured data experiences with different requirements. Determine which applies before generating anything:

- **Product Snippet**: Any page with product information (reviews, aggregators, editorial content, merchant pages). Minimum requirements are lower. Target when the merchant is NOT directly selling via the page, or when only review/rating data is available.
- **Merchant Listing**: Pages where customers can directly purchase the product. Has stricter requirements but unlocks more search features (Shopping Knowledge Panel, Popular Products, Google Images/Lens placements). Always prefer Merchant Listing markup for direct seller PDPs.

A page that meets Merchant Listing requirements automatically qualifies for Product Snippets too.

---

## Step 1: Gather Inputs

You need two things. Request both if not already provided:

**A. The PDP context** -- one of:
- The page URL (Claude will read it)
- A pasted HTML snippet from the page
- A plain-language description of what appears on the page (product name, visible price, availability label, reviews, etc.)

**B. The catalog data** -- one of:
- A raw catalog data snippet (CSV row, JSON object, feed export, Feedonomics attribute list, or similar)
- A field mapping document listing available attributes and their internal names
- A manual list of what data fields are available for this product

If the user provides only one of the two, ask for the other before proceeding. You cannot reliably generate schema from a PDP alone if you do not know what catalog fields are available, and you cannot generate accurate schema from catalog data alone if you do not know what the page actually displays (schema/page content must match or Google may suppress rich results).

---

## Step 2: Classify and Declare the Target

Based on the inputs, determine:

1. **Is this a seller page?** (Can a user add to cart / purchase directly?) If yes, target Merchant Listing. If no (review site, aggregator, editorial), target Product Snippet.

2. **Are product variants present?** (multiple colors, sizes, styles on the same page or same product family?) If yes, flag this -- variant handling has specific requirements (see Variant Handling section below).

State your classification explicitly before generating:
> "This looks like a [merchant PDP / review page / aggregator page]. I'll target [Merchant Listing / Product Snippet] markup. [If variants: Variants detected -- I'll need to know whether each variant has its own URL or all share this URL before I can finalize the structure.]"

---

## Step 3: Map Catalog Fields to Schema.org Properties

Before generating the JSON-LD, produce an explicit field mapping table. This makes gaps visible and gives the user a chance to correct or supplement before the script is generated.

| Schema.org Property | Tier | Catalog Field / Source | Value / Status |
|---|---|---|---|
| `name` | Required | [catalog field name] | [value or MISSING] |
| `offers.price` | Required (ML) | [catalog field name] | [value or MISSING] |
| `offers.priceCurrency` | Required (ML) | [field or inferred] | [value or MISSING] |
| `offers.availability` | Required (ML) | [catalog field name] | [mapped value or MISSING] |
| `offers.itemCondition` | Required (ML) | [field or default] | [value or MISSING] |
| `offers.url` | Required (ML) | [canonical URL source] | [value or MISSING] |
| `brand.name` | Required (ML) | [catalog field name] | [value or MISSING] |
| `description` | Recommended | [catalog field name] | [present / MISSING] |
| `image` | Recommended | [catalog field name] | [present / MISSING] |
| `sku` | Recommended | [catalog field name] | [value or MISSING] |
| `gtin` / `gtin14` / `gtin13` | Recommended (critical) | [catalog field name] | [value or MISSING] |
| `mpn` | Recommended | [catalog field name] | [value or MISSING] |
| `aggregateRating` | Recommended | [review data source] | [present / MISSING / N/A] |
| `offers.priceValidUntil` | Recommended | [field or N/A] | [ISO 8601 date or MISSING] |
| `offers.hasMerchantReturnPolicy` | Recommended (ML) | [policy data available?] | [present / MISSING] |
| `offers.shippingDetails` | Recommended (ML) | [shipping data available?] | [present / MISSING] |

**Tier key:**
- Required = missing this field means no rich result eligibility
- Required (ML) = required for Merchant Listing eligibility specifically
- Recommended = not required, but absence may reduce search feature coverage or trigger warnings in Rich Results Test

**GTIN note:** Even though GTIN is listed as "recommended," treat it as effectively required for Merchant Listing. Without a GTIN, Google cannot definitively identify what product you are selling or cross-reference it against its catalog. The result is reduced eligibility for programs like Popular Products, lower confidence in price comparison surfaces, and potential feed-to-page matching failures in Merchant Center. Google's own documentation calls this "limited visibility." If the catalog has a UPC, EAN, ISBN, or any 8/12/13/14-digit product code, map it here.

---

## Step 4: Generate the JSON-LD

Using the confirmed field mapping, generate the complete script. Always use this wrapper:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org/",
  "@type": "Product",
  ...
}
</script>
```

### Required properties (Product Snippet)

```json
"name": "[product name]"
```
Plus at least one of: `review`, `aggregateRating`, or `offers`.

### Required properties (Merchant Listing, in addition to above)

```json
"brand": {
  "@type": "Brand",
  "name": "[brand name]"
},
"offers": {
  "@type": "Offer",
  "url": "[canonical PDP URL]",
  "price": [numeric price, no currency symbol],
  "priceCurrency": "[ISO 4217 code, e.g. USD]",
  "availability": "https://schema.org/[InStock|OutOfStock|PreOrder|BackOrder|Discontinued|LimitedAvailability|OnlineOnly|InStoreOnly|SoldOut|PreSale]",
  "itemCondition": "https://schema.org/[NewCondition|UsedCondition|RefurbishedCondition]"
}
```

### Recommended properties (always include when data is available)

```json
"description": "[product description]",
"image": [
  "[image URL 1]",
  "[image URL 2]"
],
"sku": "[internal SKU]",
"gtin14": "[14-digit GTIN, zero-padded if needed]",
"mpn": "[manufacturer part number]",
"aggregateRating": {
  "@type": "AggregateRating",
  "ratingValue": [numeric, e.g. 4.4],
  "reviewCount": [integer],
  "bestRating": 5,
  "worstRating": 1
},
"offers": {
  ...
  "priceValidUntil": "[YYYY-MM-DD]"
}
```

### Return policy (include when available -- unlocks Merchant Listing enhancements)

```json
"offers": {
  ...
  "hasMerchantReturnPolicy": {
    "@type": "MerchantReturnPolicy",
    "applicableCountry": "[ISO 3166 country code, e.g. US]",
    "returnPolicyCategory": "https://schema.org/[MerchantReturnFiniteReturnWindow|MerchantReturnUnlimitedWindow|MerchantReturnNotPermitted]",
    "merchantReturnDays": [integer, if finite window],
    "returnMethod": "https://schema.org/[ReturnByMail|ReturnInStore|ReturnAtKiosk]",
    "returnFees": "https://schema.org/[FreeReturn|ReturnShippingFees|OriginalShippingFees]"
  }
}
```

---

## Step 5: Compliance Check

Before presenting the output, run this internal checklist and report the results alongside the script:

### Blocking issues (fix before deploying -- these disqualify rich results)
- [ ] `name` is present and non-empty
- [ ] At least one of `review`, `aggregateRating`, or `offers` is present
- [ ] If targeting Merchant Listing: `brand`, `offers.price`, `offers.priceCurrency`, `offers.availability`, `offers.itemCondition`, `offers.url` are all present
- [ ] `offers.price` is a plain number with no currency symbols or commas (e.g. `29.99` not `"$29.99"`)
- [ ] `offers.priceCurrency` is ISO 4217 (3-letter code)
- [ ] `offers.availability` uses a full schema.org URI (e.g. `https://schema.org/InStock`, not just `"InStock"`)
- [ ] `offers.itemCondition` uses a full schema.org URI
- [ ] `priceValidUntil` (if present) is ISO 8601 date format and is NOT a past date
- [ ] `aggregateRating.ratingValue` is a number, not a string
- [ ] Schema content matches what is visibly displayed on the page (price, availability, rating count must match)
- [ ] The JSON is syntactically valid (no trailing commas, all brackets closed)

### Warnings (fix to improve coverage -- will appear in Rich Results Test)
- [ ] GTIN is missing (reduces Merchant Listing matching confidence)
- [ ] `image` is missing or is not an absolute URL
- [ ] `description` is missing
- [ ] `offers` present without `aggregateRating` or `review` (Rich Results Test will flag)
- [ ] `priceValidUntil` is missing (price may not display reliably over time)
- [ ] Return policy not present (reduces Merchant Listing feature eligibility)
- [ ] Shipping details not present (reduces Merchant Listing feature eligibility)

Report results in this format:

```
Compliance status: [READY TO DEPLOY / HAS BLOCKING ISSUES / READY WITH WARNINGS]

Blocking issues: [count]
  - [description of each issue and how to fix it]

Warnings: [count]
  - [description and why it matters]

Missing data (cannot generate without it):
  - [list of fields that could not be populated from provided catalog data]
```

---

## Step 6: Present Output

Deliver the output in this order:

1. The compliance status summary (Step 5)
2. The complete `<script>` block, ready to paste into the `<head>` of the page
3. A short "What to do next" note with:
   - A link to test the output: https://search.google.com/test/rich-results (use Code Snippet mode to paste the JSON directly)
   - If warnings exist: which ones to prioritize fixing and what catalog data would be needed
   - If blocking issues exist: the exact fix needed before deploying

If blocking issues cannot be resolved because required data is missing from the catalog, produce a **partial script with clearly marked placeholders** and a prioritized shopping list of what data the user needs to source.

---

## Variant Handling

Variants (same product in multiple sizes, colors, configurations) have two valid structures depending on URL architecture:

**Each variant has its own URL** (recommended by Google)
Use one `Product` block per page. Each variant page gets its own script with its own `sku`, `gtin`, `color`, `size`, and `offers`. Do not use `hasVariant` -- just ensure each individual page has its own complete schema.

**All variants share a single URL**
Use `ProductGroup` as the outer type with `hasVariant` containing individual `Product` entries. This is more complex and should only be used when variant URLs are not available.

```json
{
  "@context": "https://schema.org/",
  "@type": "ProductGroup",
  "name": "[product family name]",
  "description": "[shared description]",
  "url": "[shared PDP URL]",
  "brand": { "@type": "Brand", "name": "[brand]" },
  "variesBy": ["https://schema.org/color", "https://schema.org/size"],
  "hasVariant": [
    {
      "@type": "Product",
      "name": "[variant name]",
      "sku": "[variant SKU]",
      "gtin14": "[variant GTIN]",
      "color": "[color]",
      "size": "[size]",
      "offers": { ... }
    }
  ]
}
```

**Variant rule:** `variesBy` must use full schema.org URIs (e.g. `https://schema.org/color`), not plain text strings. This is a common error that causes validation warnings.

---

## Common Errors Reference

| Error | Cause | Fix |
|---|---|---|
| Price not displaying in rich result | `priceValidUntil` is a past date or missing | Update to a future date in YYYY-MM-DD format |
| Schema/page mismatch warning | Price or availability in JSON-LD does not match visible page content | Ensure the script is dynamically generated from the same data source as the page display |
| `availability` not recognized | Using short form like `"InStock"` instead of full URI | Use `"https://schema.org/InStock"` |
| Rating not showing | `aggregateRating.ratingValue` is a string `"4.4"` not a number `4.4` | Remove quotes from numeric values |
| Merchant Listing not eligible | `brand` missing from Product | Add `brand` object with `@type: Brand` and `name` |
| GTIN rejected | UPC passed as 12 digits without zero-padding | Pad to 14 digits: prepend `"00"` to a 12-digit UPC |
| JavaScript-generated markup ignored by Shopping crawl | Schema injected via client-side JS | Move schema to server-rendered HTML; Shopping crawls are less reliable with dynamic markup |
| `Car` subtype loses rating eligibility | `@type: "Car"` used alone | Use `"@type": ["Product", "Car"]` |
| Pros/cons not eligible | Used on a merchant page | Pros/cons structured data is only eligible on editorial review pages, not merchant PDPs |

---

## References

- Product Snippet spec: https://developers.google.com/search/docs/appearance/structured-data/product-snippet
- Merchant Listing spec: https://developers.google.com/search/docs/appearance/structured-data/merchant-listing
- Product Variants spec: https://developers.google.com/search/docs/appearance/structured-data/product-variants
- Rich Results Test: https://search.google.com/test/rich-results
- Schema Markup Validator (syntax only, no Google-specific checks): https://validator.schema.org/
- ISO 4217 currency codes: https://en.wikipedia.org/wiki/ISO_4217
- schema.org/Product full type definition: https://schema.org/Product