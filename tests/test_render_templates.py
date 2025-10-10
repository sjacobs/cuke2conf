from cuke2confluence.render import build_env, render_storage_xml

def test_render_storage_xml(sample_json_path, templates_dir, tmp_out):
    xml, atts = render_storage_xml("My Report", str(sample_json_path), str(templates_dir))
    # grundlegende Marker vorhanden
    assert "<h1>My Report</h1>" in xml
    assert "Features</h2>" in xml
    # Expand-Makros gerendert
    assert 'ac:name="expand"' in xml
    # Status-Makros vorhanden
    assert 'ac:name="status"' in xml
    # Attachment-Referenzen eingebaut:
    assert 'ri:attachment ri:filename="' in xml
