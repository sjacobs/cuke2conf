from cuke2confluence.render import parse_cucumber_json, normalize_duration_to_seconds

def test_parse_counts_and_durations(sample_json_path):
    features, totals, all_atts = parse_cucumber_json(str(sample_json_path))
    assert len(features) == 1
    f = features[0]
    assert f["name"] == "PDF generation"
    assert f["passed"] + f["failed"] + f["skipped"] == 1  # 1 Szenario
    assert f["failed"] == 1

    # Dauer aus ns: 1.2ms + 4.2s ~ 4.2012s
    assert totals["duration"] > 4.2 and totals["duration"] < 4.3
    assert totals["scenarios"] == 1
    assert totals["failed"] == 1

    # Attachments gesammelt
    assert len(all_atts) == 3  # png, txt, json
    mimes = {a["mime"] for a in all_atts}
    assert "image/png" in mimes
    assert "text/plain" in mimes
    assert "application/json" in mimes

def test_normalize_duration():
    assert normalize_duration_to_seconds(1200000) == 0.0012    # ns
    assert normalize_duration_to_seconds(0.5) == 0.5           # s
