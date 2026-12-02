import base64
import json

import check_deliverability as cd

KEY_1024 = base64.b64encode(b"\x30" * 162).decode()
KEY_2048 = base64.b64encode(b"\x30" * 294).decode()


def healthy(fake_dns):
    return fake_dns(
        {
            ("example.org", "TXT"): [
                "v=spf1 include:_spf.esp.test -all",
                "google-site-verification=x",
            ],
            ("_spf.esp.test", "TXT"): ["v=spf1 ip4:192.0.2.0/24 include:_b.esp.test ~all"],
            ("_b.esp.test", "TXT"): ["v=spf1 ip4:198.51.100.0/24 ~all"],
            ("selector1._domainkey.example.org", "TXT"): [f"v=DKIM1; k=rsa; p={KEY_2048}"],
            ("_dmarc.example.org", "TXT"): ["v=DMARC1; p=reject; rua=mailto:d@example.org"],
            ("example.org", "MX"): ["0 example-org.mail.protection.outlook.com"],
            ("_mta-sts.example.org", "TXT"): ["v=STSv1; id=1"],
            ("_smtp._tls.example.org", "TXT"): ["v=TLSRPTv1; rua=mailto:t@example.org"],
        }
    )


def test_healthy_domain_scores_high(fake_dns):
    results = cd.run_checks("example.org", healthy(fake_dns), set(), [], False, [], fetch=False)
    assert results["spf"]["lookup_count"] == 2
    assert results["spf"]["enforcement"] == "hard_fail"
    assert results["dkim"]["status"] == "found"
    assert results["dmarc"]["policy"] == "reject"
    assert results["mx"]["provider"] == "Microsoft 365"
    assert results["health_score"] >= 90
    assert results["bulk_sender_readiness"]["dmarc_published"] == "pass"


def test_spf_lookup_limit_and_multiple_records(fake_dns):
    records = {
        ("big.test", "TXT"): [
            "v=spf1 " + " ".join(f"include:i{n}.test" for n in range(11)) + " -all",
            "v=spf1 -all",
        ]
    }
    records.update({(f"i{n}.test", "TXT"): ["v=spf1 -all"] for n in range(11)})
    spf = cd.check_spf(fake_dns(records), "big.test")
    messages = " ".join(i["message"] for i in spf["issues"])
    assert spf["lookup_count"] == 11
    assert "limit 10" in messages and "Multiple SPF" in messages


def test_spf_void_lookups_and_plus_all(fake_dns):
    spf = cd.check_spf(
        fake_dns(
            {
                ("v.test", "TXT"): [
                    "v=spf1 include:gone1.test include:gone2.test include:gone3.test +all"
                ]
            }
        ),
        "v.test",
    )
    assert spf["void_lookups"] == 3
    assert spf["enforcement"] == "pass_all"
    assert sum(i["severity"] == "high" for i in spf["issues"]) >= 2


def test_dkim_unknown_is_not_missing(fake_dns):
    dkim = cd.check_dkim(fake_dns({}), "nokeys.test")
    assert dkim["status"] == "unknown" and not dkim["found"]
    assert dkim["issues"][0]["severity"] == "medium"


def test_dkim_explicit_selector_and_weak_key(fake_dns):
    dns = fake_dns({("s9._domainkey.k.test", "TXT"): [f"v=DKIM1; p={KEY_1024}"]})
    dkim = cd.check_dkim(dns, "k.test", ["s9", "absent"])
    assert dkim["keys"][0]["key_bits"] == 1024
    assert any("2048" in i["message"] for i in dkim["issues"])
    assert any("'absent'" in i["message"] for i in dkim["issues"])


def test_dmarc_tree_walk_and_external_rua(fake_dns):
    dns = fake_dns(
        {
            ("_dmarc.example.org", "TXT"): [
                "v=DMARC1; p=quarantine; sp=reject; pct=50; rua=mailto:x@reports.vendor.test"
            ]
        }
    )
    dmarc = cd.check_dmarc(dns, "mail.example.org")
    assert dmarc["source"] == "example.org" and dmarc["inherited"]
    assert dmarc["policy"] == "reject"  # sp applies to the subdomain
    messages = " ".join(i["message"] for i in dmarc["issues"])
    assert "pct=50" in messages and "external" in messages


def test_null_mx(fake_dns):
    mx = cd.check_mx(fake_dns({("n.test", "MX"): ["0 ."]}), "n.test")
    assert mx["null_mx"]


def test_bimi_needs_enforcement(fake_dns):
    dns = fake_dns({("default._bimi.b.test", "TXT"): ["v=BIMI1; l=https://b.test/l.svg"]})
    bimi = cd.check_bimi(dns, "b.test", {"policy": "none", "pct": None})
    assert any("enforcement" in i["message"] for i in bimi["issues"])


def test_blocklist_listing_and_refusal(fake_dns):
    dns = fake_dns(
        {
            ("7.113.0.203.zen.spamhaus.org", "A"): ["127.0.0.2"],
            ("bl.test.dbl.spamhaus.org", "A"): ["127.255.255.254"],
        }
    )
    bl = cd.check_blocklists(dns, "bl.test", ["203.0.113.7"])
    assert bl["listed"][0]["list"] == "zen.spamhaus.org"
    assert any("refused" in u for u in bl["unknown"])


def test_cli_json_only_and_shortcut(fake_dns, capsys):
    code = cd.main(
        ["https://www.Example.org/path", "--json", "--spf", "--only", "dmarc"],
        lookup=healthy(fake_dns),
    )
    out = json.loads(capsys.readouterr().out)
    assert code == 0 and out["domain"] == "example.org"
    assert set(out) >= {"spf", "dmarc"} and "dkim" not in out


def test_cli_fail_under(fake_dns, capsys):
    assert (
        cd.main(["empty.test", "--json", "--no-http", "--fail-under", "50"], lookup=fake_dns({}))
        == 1
    )
    capsys.readouterr()
