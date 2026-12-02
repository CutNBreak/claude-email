# Email HTML Technical Standards

This reference provides technical standards for HTML email development, including rendering quirks, responsive design, dark mode, image optimization, Gmail clipping rules, and how mailbox AI features and privacy protection change what recipients see.

Check a built email with the plugin's analyser (standard library only):

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/email/scripts/analyze_email_html.py <file.html> --json [--kind marketing|transactional]
python3 ${CLAUDE_PLUGIN_ROOT}/skills/email/scripts/score_subject_line.py --subject "..." --preheader "..." --json
```

---

## Email Client Market Share (2025)

| Email Client | Market Share | Engine | Key Quirks |
|--------------|--------------|--------|------------|
| Apple Mail (iOS/macOS) | 49-58% | WebKit | Dark mode aggressive, media queries supported; AI summaries can replace preview text |
| Gmail (web/app) | 26-31% | Proprietary | Drops whole `<style>` block on errors, clips >102KB, proxies images |
| Classic Outlook for Windows | 6-8% (both Windows Outlooks) | Microsoft Word | No CSS3, table-only layouts, VML for background images |
| New Outlook for Windows | (see above) | Web (same as Outlook.com) | Renders like Outlook.com; no Word engine, no VML |
| Yahoo Mail | 3-5% | Proprietary | Inconsistent media query support |
| Outlook.com | 2-4% | Proprietary | Better than classic Outlook |
| Other (Samsung, AOL, etc.) | 5-10% | Varies | Test individually if >2% of audience |

Shares are indicative and come from open tracking, which Apple Mail Privacy Protection inflates for Apple Mail. Use your ESP's client report for your own list. Classic and new Outlook for Windows coexist in organisations; test both.

**Critical takeaway**: Design for Apple Mail (majority), test in Gmail (quirky), assume classic Outlook is broken (it is).

---

## HTML Rendering Rules

### Layout Architecture

**Use table-based layouts.** No Grid, no Flexbox, no modern CSS positioning (classic Outlook ignores them).

```html
<!-- CORRECT: Table-based layout -->
<table role="presentation" cellspacing="0" cellpadding="0" border="0" width="100%">
  <tr>
    <td align="center" style="padding: 20px;">
      <table role="presentation" cellspacing="0" cellpadding="0" border="0" width="600">
        <tr>
          <td style="padding: 20px; background-color: #ffffff;">
            Email content here
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>

<!-- WRONG: Flexbox (breaks in classic Outlook and others) -->
<div style="display: flex; justify-content: center;">
  <div style="width: 600px;">
    Email content here
  </div>
</div>
```

**Required table attributes:**
- `role="presentation"` (accessibility, tells screen readers this is layout, not data)
- `cellspacing="0"` (removes default spacing)
- `cellpadding="0"` (removes default padding)
- `border="0"` (removes default border)
- `width` attribute (not just CSS) for classic Outlook

### Maximum Width

| Device | Max Width | Notes |
|--------|-----------|-------|
| Desktop optimal | 600px | Fits all preview panes |
| Desktop absolute max | 640px | Gmail preview pane limit |
| Mobile | 100% | Fluid width, min 320px |

**Implementation:**
```html
<table role="presentation" width="600" style="max-width: 600px; width: 100%;">
  <!-- Classic Outlook reads width attribute, modern clients read max-width CSS -->
</table>
```

### Inline CSS (Critical)

**Inline all critical CSS.** Gmail supports an embedded `<style>` block in the `<head>`, but discards the whole block if any of it is invalid or it is too large, and some contexts (forwarding, some third-party accounts in Gmail apps) lose it. Use `<style>` only for media queries, dark mode and other progressive enhancement.

```html
<!-- CORRECT: Inline styles -->
<td style="font-family: Arial, sans-serif; font-size: 16px; line-height: 24px; color: #333333;">

<!-- WRONG: Critical styling only in a class -->
<style>
  .body-text { font-family: Arial, sans-serif; }
</style>
<td class="body-text">
```

**Exception:** Media queries must be in `<style>` tags (classic Outlook ignores them; Apple Mail and Gmail apps read them).

### Web-Safe Fonts

Gmail and Outlook have limited font support. Use web-safe fonts or specify fallbacks.

| Font Family | Safe? | Fallback |
|-------------|-------|----------|
| Arial | ✅ | Helvetica, sans-serif |
| Helvetica | ✅ | Arial, sans-serif |
| Georgia | ✅ | Times New Roman, serif |
| Times New Roman | ✅ | Times, serif |
| Courier New | ✅ | Courier, monospace |
| Verdana | ✅ | Geneva, sans-serif |
| Trebuchet MS | ⚠️ | Arial, sans-serif (not on all systems) |
| Custom fonts (web fonts) | ❌ | Fallback to web-safe required |

**Implementation:**
```css
font-family: 'Custom Font', Arial, Helvetica, sans-serif;
```

**Custom fonts via @import or `<link>`:** Supported in Apple Mail and some modern clients. Always include web-safe fallback. Not worth the risk for most campaigns.

### Color Codes

Use 6-character hex codes: `#FF5733` (not `#F53` or `rgb()`). Set `bgcolor` attribute on `<td>` as classic Outlook fallback alongside `style="background-color: ..."`.

### Spacing and Padding

**Use padding on `<td>`, not margin on elements.** Classic Outlook ignores margins on many elements. Always reset with `margin: 0; padding: 0;` on headings and paragraphs, then apply padding to the parent `<td>`.

---

## Responsive Design

### Mobile-First Statistics

Most consumer email is opened on phones, but device share varies widely by list and is inflated by Apple MPP prefetching. Read your ESP's device report; design mobile-first regardless.

### Breakpoints

| Breakpoint | Width | Target Device |
|------------|-------|---------------|
| Desktop | 600-640px | Default (no media query) |
| Tablet | 480-600px | `@media (max-width: 600px)` |
| Mobile | 320-480px | `@media (max-width: 480px)` |

**Approach:** Design for desktop (600px), use media queries to adapt for mobile (single column, larger text, stacked elements).

### Media Query Classes

Use `@media only screen and (max-width: 600px)` with `!important` overrides:
- `.mobile-full-width` → `width: 100% !important; max-width: 100% !important;`
- `.mobile-padding` → `padding: 10px !important;`
- `.mobile-font-size` → `font-size: 16px !important; line-height: 24px !important;`
- `.mobile-hide` → `display: none !important;`
- `.mobile-stack` → `display: block !important; width: 100% !important;`

### Touch Targets (Critical)

**Minimum button size: 44x44px** (Apple Human Interface Guidelines). Use `<table role="presentation">` with `<td>` containing an `<a>` with `padding: 14px 28px`. Minimum 10px padding around all tappable links.

### Font Sizes

| Element | Desktop | Mobile | Notes |
|---------|---------|--------|-------|
| Body text | 14-16px | 16px | 16px prevents iOS zoom |
| Headings (H1) | 28-32px | 24-28px | Scale down on mobile |
| Headings (H2) | 22-26px | 20-24px | |
| Buttons | 16px | 16-18px | Always readable |
| Fine print | 12px | 14px | Legal, footer |

**Mobile font rule:** Minimum 14px for any text, 16px for body (prevents auto-zoom on iOS).

### Single-Column Stacking

Desktop two-column layouts must stack on mobile. Use `class="mobile-stack"` on `<td>` elements and `@media (max-width: 600px) { .mobile-stack { display: block !important; width: 100% !important; } }` to make columns stack vertically.

---

## Dark Mode Compatibility

### Prevalence

- **Apple Mail**: Automatic dark mode on iOS and macOS; honors your `prefers-color-scheme` styles when the color-scheme meta tags are present, otherwise inverts
- **Gmail apps**: Apply their own partial or full color inversion; they do not honor `prefers-color-scheme`
- **Outlook** (Outlook.com, new Outlook, mobile apps): Rewrite colors and mark what they changed with `data-ogsc` / `data-ogsb`
- **Classic Outlook for Windows**: Inverts colors unpredictably

A large minority of opens happen in dark mode; design every email to survive inversion.

### Three Approaches

#### 1. Media Query Approach (Best)

```html
<style>
  @media (prefers-color-scheme: dark) {
    body {
      background-color: #000000 !important;
      color: #FFFFFF !important;
    }
    .dark-bg {
      background-color: #1C1C1C !important;
    }
    .dark-text {
      color: #E0E0E0 !important;
    }
  }
</style>
```

**Support:** Apple Mail (macOS/iOS) and some other WebKit-based clients. Gmail ignores it.

#### 2. Data Attributes (Outlook-Specific)

Outlook.com and the Outlook apps add `data-ogsc` (original text color) and `data-ogsb` (original background color) to elements whose colors they changed. Target them from `<style>` to set your own dark colors:

```html
<style>
  [data-ogsc] .dark-text { color: #E0E0E0 !important; }
  [data-ogsb] .dark-bg { background-color: #1C1C1C !important; }
</style>
```

#### 3. Meta Tag

```html
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
```

**Effect:** Declares that the email supports both schemes, so Apple Mail applies your `prefers-color-scheme` styles instead of inverting. The analyser flags dark-mode styles that lack it.

### Design Rules for Dark Mode

| Rule | Why |
|------|-----|
| Avoid pure white backgrounds (`#FFFFFF`) | Becomes blinding in dark mode; use `#FAFAFA` or `#F5F5F5` |
| Avoid pure black text (`#000000`) | Reduced contrast in dark mode; use `#333333` |
| Add borders to images | White-background PNGs disappear in dark mode |
| Test logos | White logos disappear; provide dark-mode variant |
| Use transparent PNGs cautiously | May blend into background |

### Logo Dark Mode Fix

**Option 1:** Add `border: 1px solid #CCCCCC` to prevent disappearing on dark backgrounds.
**Option 2:** Use two image tags (`.light-logo` and `.dark-logo`) with `@media (prefers-color-scheme: dark)` to swap between them (Apple Mail only; elsewhere the light logo shows).

---

## Image Optimization

### Email Size Limits

| Metric | Ideal | Absolute Max | Consequence |
|--------|-------|--------------|-------------|
| Total email HTML size | <60KB | 102KB | Gmail clips emails >102KB |
| Individual image size | <200KB | 1MB | Slow load, blocked images |
| Image count | 5-10 | 20 | More images = more blocking risk |

**Gmail clipping:** If HTML exceeds 102KB, Gmail truncates the email and shows a "[Message clipped] View entire message" link. This hides the footer and unsubscribe link and breaks CTAs.

### Text-to-Image Ratio

**Minimum 60% text, maximum 40% images** (by email height, not file size).

**Why:**
- Spam filters flag image-heavy emails
- Some recipients and corporate clients block images by default
- Accessibility (screen readers can't read images without alt text)
- AI summaries (Gmail, Apple Intelligence) read the text, not the images

### Retina Display Optimization

Save images at 2x resolution, display at 1x via `width`/`height` attributes. 2x images are ~3-4x larger; use TinyPNG or ImageOptim to compensate.

### Alt Text (Required)

**Every image needs alt text.**

```html
<img src="product.jpg" alt="Blue running shoes - $79.99" width="300" height="200" style="display: block;" />
```

**Alt text best practices:**
- Describe the image for screen readers
- Include key info (price, CTA) if image contains text
- For decorative images, use `alt=""` (empty, not missing)
- Max 125 characters (screen readers truncate)

### Image Blocking

Classic Outlook and many corporate setups block remote images until the reader allows them. Fallback strategies: always include alt text, set `bgcolor` on image `<td>`, never put CTA text inside images (use HTML text buttons).

### Image Formats

| Format | Use Case | Compression | Transparency |
|--------|----------|-------------|--------------|
| JPEG | Photos, gradients | Lossy (60-80% quality) | No |
| PNG | Logos, text, icons | Lossless | Yes |
| GIF | Animations, simple graphics | Lossless (256 colors max) | Yes |
| WebP | Modern alternative (not safe) | Lossy/lossless | Yes |
| SVG | Vectors (not safe for email) | Lossless | Yes |

**Email-safe formats:** JPEG, PNG, GIF. Avoid WebP and SVG (limited support).

### Compression

Use TinyPNG, ImageOptim, or Squoosh. Target: <100KB per image, <50KB for logos/icons.

---

## Gmail-Specific Rules

### Clipping Threshold

**Gmail clips emails exceeding 102KB total HTML size.** This includes:
- HTML markup
- Inline CSS
- Inline SVG (don't use)
- Base64-encoded images (don't use)

**Does NOT include:**
- External images (loaded via `<img src>`)

**How to check email size:**
1. Run `analyze_email_html.py <file.html> --json` and read `size_kb`, `gmail_clip_risk` (over 90KB) and `gmail_clip_critical` (over 102KB)
2. Aim for <60KB; ESP tracking links and wrapping add size after you export

**If email exceeds 102KB:**
- Remove inline SVG (use PNG instead)
- Minify HTML (remove whitespace, comments)
- Remove duplicated inline styles and unused `<style>` rules
- Split into multi-part email (not recommended)

### Gmail Style Block Limit

Gmail enforces an **8,192 character limit on `<style>` blocks**. If your embedded CSS exceeds this, Gmail strips the entire `<style>` tag rather than partially rendering it. This is separate from the 102KB clipping threshold.

**Mitigation:**
- Inline critical CSS on elements
- Keep `<style>` blocks under 8,192 characters (for media queries and progressive enhancement)
- Minify CSS and validate it: one invalid rule can cost the whole block

### Gmail Caching and CSS

Gmail serves images through its own proxy and caches them; add cache-busting query params (`?v=2`) for updated images. External `<link>` stylesheets are not loaded.

### Promotions Tab

Gmail's Promotions tab sorts by relevance by default on mobile personal accounts, ranking brands the user engages with. Promotions annotations (deal badges, carousels) are optional markup for the consumer Promotions tab only.

---

## Preheader Text

**Preheader text** is the snippet shown after the subject line in inbox previews.

**Character limits:**
- Mobile (Apple Mail): 30-40 characters
- Desktop (Gmail): 80-100 characters
- Outlook: 50-70 characters

**Implementation:** Use hidden `<div>` with `display: none; max-height: 0px; overflow: hidden; mso-hide: all;` immediately after `<body>`.

**Rules:** 30-80 characters, expand the subject line (don't repeat it), include a CTA or value proposition. Score subject and preheader together with `score_subject_line.py`.

### AI Summaries Replace Previews

Mailbox AI now summarizes the body, and the summary can replace the preview text:
- **Apple Mail** (Apple Intelligence): summaries under unread messages replace the preview text unless the user turns them off; Priority Messages surface at the top
- **Gmail**: AI Overview conversation summaries (free to everyone in US English since January 2026; on by default for Workspace users from 2026-11-10) and Gemini summary cards in the mobile apps on long threads; AI Inbox (beta, paid plans) uses the Primary tab only, not Promotions or Social
- **Outlook** (Copilot) and **Yahoo** (Catch Up) offer recipient-side summaries

So:
- Put the key message, offer and CTA in the **first lines of visible body text**, in plain HTML text, not in images
- Keep the preheader, but do not rely on it alone; it is not shown when a summary replaces it
- Avoid hidden text that contradicts the visible body (summaries and filters may read it)
- How much summaries change clicks is UNCONFIRMED by any primary source

### Apple Mail Privacy Protection

Apple Mail Privacy Protection pre-fetches remote content, including tracking pixels, through relays regardless of whether the message is read, and hides IP address and location. Opens are therefore not a reliable signal: measure clicks, replies and conversions, and do not use opens for engagement-based segmentation, warmup selection or send-time optimization.

---

## Accessibility Standards

### Semantic HTML

Use semantic tags where supported:
- `<h1>`, `<h2>` for headings (not `<font size="5">`)
- `<p>` for paragraphs
- `<a>` for links (not `<span onclick>`)

**Note:** Classic Outlook renders `<h1>` as Times New Roman by default. Override:
```html
<h1 style="margin: 0; font-family: Arial, sans-serif; font-size: 28px; font-weight: bold; color: #333333;">
  Heading
</h1>
```

### Role Attribute for Tables

```html
<table role="presentation" cellspacing="0" cellpadding="0" border="0">
```

**Why:** Tells screen readers this table is for layout, not data. Without it, screen readers announce "table with 3 columns, 5 rows" (confusing).

### Link Descriptiveness

**Avoid "click here."** Use descriptive link text.

```html
<!-- CORRECT -->
<a href="https://example.com/pricing">View our pricing plans</a>

<!-- WRONG -->
<a href="https://example.com/pricing">Click here</a>
```

### Color Contrast

WCAG AA standard: **4.5:1 contrast ratio** for normal text, **3:1 for large text** (18pt+ or 14pt+ bold).

**Tools:** WebAIM Contrast Checker, Coolors Contrast Checker.

---

## Outlook-Specific Hacks

Classic Outlook for Windows uses the **Microsoft Word rendering engine**. This breaks most modern CSS. New Outlook for Windows, Outlook.com and Outlook for Mac/mobile render HTML like a web client and ignore the hacks below.

### Conditional Comments

Use `<!--[if mso]>...<![endif]-->` to target classic Outlook only: style and font overrides, spacing fixes, and content visibility.

### VML for Background Images

Classic Outlook doesn't support CSS `background-image`. Use VML (Vector Markup Language) with `v:rect` and `v:fill type="frame"` wrapped in `<!--[if mso]>` conditional comments. **Modern approach:** Avoid background images in classic Outlook entirely. Use solid colors or table `bgcolor` instead.

---

## Testing Checklist

Before sending, test in:

| Client | Priority | Why |
|--------|----------|-----|
| Apple Mail (iOS) | Critical | Largest share, dark mode, AI summaries |
| Gmail (web) | Critical | Second largest, clips >102KB |
| Gmail (Android/iOS app) | High | Dark mode inversion, summary cards |
| Classic Outlook (Windows) | High | Word engine breaks layouts |
| New Outlook (Windows) / Outlook.com | Medium | Web rendering, `data-ogsc` dark mode |
| Yahoo Mail | Medium | Quirky media query support |

**Testing tools:**
- Litmus (paid): Tests 90+ clients, screenshots
- Email on Acid (paid): Similar to Litmus
- Testi@ (free): Limited clients, slower
- Manual testing: Send to yourself on 3-5 clients
- `analyze_email_html.py`: static checks before any send

---

## Performance Checklist

- [ ] `analyze_email_html.py --json` run, high-severity issues fixed
- [ ] Total HTML size <60KB (Gmail clipping)
- [ ] Individual images <200KB
- [ ] Text-to-image ratio 60/40 minimum
- [ ] All images have alt text
- [ ] All critical CSS inlined
- [ ] Web-safe fonts used
- [ ] 44x44px minimum touch targets
- [ ] Mobile font size 14px+ (16px for body)
- [ ] Responsive breakpoints at 600px and 480px
- [ ] Dark mode styles defined, color-scheme meta tags present
- [ ] Preheader text 30-80 characters; key message also in the first lines of body text
- [ ] Tested in Apple Mail, Gmail, classic and new Outlook
- [ ] No Grid/Flexbox layouts (tables only)

---

## Anti-Patterns (Never Do This)

| Anti-Pattern | Why | Fix |
|--------------|-----|-----|
| All-image email | Spam filters, accessibility, nothing for AI summaries to read | 60/40 text-to-image |
| Flexbox/Grid layouts | Breaks in classic Outlook | Table-based layouts |
| Critical CSS only in `<style>` or `<link>` | `<link>` is not loaded; Gmail drops invalid or oversized `<style>` | Inline all critical CSS |
| Base64-encoded images | Bloats HTML size, Gmail clips | External image URLs |
| Forms/JavaScript | Stripped by all clients | Link to landing page |
| Custom fonts without fallback | Renders as Times New Roman | Web-safe fallback |
| Single image as CTA | Blocked images = no CTA | HTML button with text |
| Key message only in preheader | AI summaries can replace the preview | Lead the body with it |

See the `email-write` sub-skill for a complete HTML email boilerplate with responsive design, dark mode, and Outlook conditional comments.

---

## Sources (checked 2026-12-02)

- Gmail AI and inbox: https://blog.google/products-and-platforms/products/gmail/gmail-is-entering-the-gemini-era/ ; https://workspaceupdates.googleblog.com/2025/05/gemini-summary-cards-gmail-app.html ; https://workspaceupdates.googleblog.com/2026/11/expanding-gemini-in-gmail-to-more-Google-Workspace-users.html ; https://support.google.com/mail/answer/16845247 ; https://blog.google/products-and-platforms/products/gmail/one-stop-purchase-tracking-in-gmail/ ; https://developers.google.com/workspace/gmail/promotab
- Apple: https://support.apple.com/guide/mac-help/mchlb2dbea8f ; https://support.apple.com/guide/iphone/use-mail-privacy-protection-iphf084865c7/ios ; https://www.apple.com/legal/privacy/data/en/mail-privacy-protection/
- Outlook and Yahoo: https://support.microsoft.com/en-us/outlook/frequently-asked-questions-about-copilot-in-outlook ; https://support.microsoft.com/en-us/outlook/getstarted/what-s-new-in-new-outlook-for-windows ; https://www.yahooinc.com/press/yahoo-rolls-out-new-catch-up-feature-to-help-users-tackle-inbox-overload
