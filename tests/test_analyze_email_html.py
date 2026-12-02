from analyze_email_html import analyze

GOOD = """<!doctype html><html lang="en"><head>
<meta name="viewport" content="width=device-width"><meta name="color-scheme" content="light dark">
<title>Spring update</title><style>@media (prefers-color-scheme: dark){.b{background:#111}}
.w{max-width:600px}</style></head><body>
<div class="preheader" style="display:none">Three site-safety changes for spring, and a new booking link inside.</div>
<table role="presentation" width="600"><tr><td style="font-size:16px">
Hello, here is our spring update with the changes to site safety and bookings this season.
<img src="https://cdn.example.com/logo.png" alt="Example logo" width="120">
<a href="https://example.com/book">Book a job</a></td></tr>
<tr><td>Example Pty Ltd, ABN 12 345 678 901, 1 Main St, Perth WA 6000.
<a href="https://example.com/unsub">Unsubscribe</a></td></tr></table></body></html>"""


def checks(result):
    return {(i["check"], i["severity"]) for i in result["issues"]}


def test_good_email_is_clean():
    r = analyze(GOOD)
    assert r["score"] >= 95, r["issues"]
    assert r["preheader"]["found"] and r["compliance"]["physical_address"]
    assert r["compliance"]["sender_id"] and r["links"]["has_unsubscribe"]


def test_phishing_style_link_text():
    r = analyze(
        GOOD.replace(
            '<a href="https://example.com/book">Book a job</a>',
            '<a href="https://evil.test/x">www.mybank.com</a>',
        )
    )
    assert ("links", "high") in checks(r)
    assert r["links"]["mismatched_text"]


def test_same_site_link_text_is_not_mismatch():
    r = analyze(GOOD.replace("Book a job", "example.com/book"))
    assert not r["links"]["mismatched_text"]


def test_transactional_skips_marketing_rules():
    html = GOOD.replace('<a href="https://example.com/unsub">Unsubscribe</a>', "")
    assert ("compliance", "high") in checks(analyze(html))
    assert not any(
        i["check"] == "compliance" for i in analyze(html, kind="transactional")["issues"]
    )


def test_image_only_and_data_uri():
    r = analyze('<html><body><img src="data:image/png;base64,AAAA"></body></html>')
    assert ("images", "high") in checks(r)
    assert r["images"]["data_uri"] == 1 and r["images"]["missing_alt"] == 1


def test_gmail_clip():
    r = analyze(GOOD + "<!--" + "x" * 110_000 + "-->")
    assert r["gmail_clip_critical"] and ("size", "high") in checks(r)


def test_flexbox_and_insecure_links():
    r = analyze(
        GOOD.replace(".w{max-width:600px}", ".w{display:flex}").replace(
            "https://example.com/book", "http://example.com/book"
        )
    )
    assert ("layout", "medium") in checks(r) and r["links"]["insecure"] == 1
