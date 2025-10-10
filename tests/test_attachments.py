from cuke2confluence.render import parse_cucumber_json

def test_attachments_model(sample_json_path):
    features, totals, all_atts = parse_cucumber_json(str(sample_json_path))
    step = features[0]["scenarios"][0]["steps"][-1]
    atts = step["attachments"]
    assert len(atts) == 3
    # Bild
    img = next(a for a in atts if a["is_image"])
    assert img["fname"].endswith(".png")
    assert img["bytes"] is not None
    # Text
    txt = next(a for a in atts if a["mime"].startswith("text/"))
    assert txt["text"] == "test log"
    # JSON
    j = next(a for a in atts if a["mime"] == "application/json")
    assert j["text"] == '{"k":"v"}'
