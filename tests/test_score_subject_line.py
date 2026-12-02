import json

import score_subject_line as ssl


def test_clear_subject_scores_well():
    assert ssl.score_subject_line("Your March invoice is ready")["score"] >= 80


def test_abusive_subject_scores_low():
    r = ssl.score_subject_line("RE: FREE money!!! ACT NOW 💰💰💰")
    issues = " ".join(r["breakdown"]["formatting"]["issues"])
    assert r["score"] < 40
    assert "deceptive" in issues and "emoji" in issues and "Shouting" in issues


def test_fake_reply_allowed_for_transactional():
    r = ssl.score_subject_line("Re: your quote for 12 Main St", kind="transactional")
    assert not any("deceptive" in i for i in r["breakdown"]["formatting"]["issues"])


def test_accents_are_not_emoji():
    r = ssl.score_subject_line("Café, crème brûlée and piñata night")
    assert not any("emoji" in i for i in r["breakdown"]["formatting"]["issues"])


def test_merge_tag_syntaxes():
    for subject in (
        "{{ first_name }}, quick question",
        "*|FNAME|*, quick question",
        "%%FirstName%%, quick question",
        "{first_name}, quick question",
    ):
        assert ssl.score_subject_line(subject)["breakdown"]["engagement"]["merge_tags"], subject


def test_preheader_repeating_subject():
    r = ssl.score_subject_line("Spring update", "Spring update from the team")
    assert r["breakdown"]["preheader"]["score"] < 0


def test_cli_accepts_flag_and_batch(tmp_path, capsys):
    assert ssl.main(["--subject", "Hello there friend", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["subject"] == "Hello there friend"
    batch = tmp_path / "s.txt"
    batch.write_text("One subject here\nAnother subject line\n", encoding="utf-8")
    assert ssl.main(["--batch", str(batch), "--json", "--fail-under", "101"]) == 1
    assert len(json.loads(capsys.readouterr().out)) == 2
