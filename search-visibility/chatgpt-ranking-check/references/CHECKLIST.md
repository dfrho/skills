# ChatGPT Ranking Checklist

Based on what ChatGPT's own leaked debug data showed it rewarded (Metehan Yesilyurt, TechSEOConnect 2026), plus what AI agents need to get into your site. Start with your 10 to 20 most important pages.

## Get picked: what the leak showed

| # | Check | You pass if |
|---|---|---|
| 1 | Visible date | A real "Updated [date]" sits near the top of the page, not just in the footer. |
| 2 | Matching date for machines | Your schema has a dateModified that matches the visible date. |
| 3 | Real refresh | Your key pages got a real content update in the last 30 days (new prices, FAQs, examples). Never change only the date. |
| 4 | Answer in the first 200 words | The first 200 words say what you offer, who it's for, where, and a price. No slogan, no long intro. |
| 5 | Headings every 150 to 200 words | No section runs over about 400 words. No section starts with "This" or "It". |
| 6 | Real tables | Prices and comparisons are real HTML tables, not images. |
| 7 | One clean URL | Each page has a canonical tag. Tracking links (utm, gclid) and slash variants all point to one URL. |
| 8 | Proof pages | Pricing or services with prices, about, reviews, contact and a "how it works" or comparison page all exist and can be indexed. |
| 9 | Content without JavaScript | "View source" shows your actual words, not just a script. |

## Get in: what AI agents need

| # | Check | You pass if |
|---|---|---|
| 10 | AI search bots allowed | OAI-SearchBot and ChatGPT-User get a 200, and robots.txt doesn't block them. Check your CDN or firewall too. |
| 11 | Sitemap | sitemap.xml lists your key pages with real last-modified dates. |
| 12 | Schema | Organization or LocalBusiness on the home page (name, phone, address or service area, logo). Service, Product or Article schema on the right pages. |
| 13 | llms.txt | An llms.txt file names your business and links your key pages. (It helps agents read the site. It is not a Google ranking factor.) |
| 14 | WebMCP (optional) | Only if you have forms or bookings agents should complete. It's an early Chrome trial, so no rush. |

Remember: the numbers in the leak came from single samples and ChatGPT changes constantly. Build on the patterns. Nothing guarantees a citation.
