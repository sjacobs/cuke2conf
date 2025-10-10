import json
import os
import tempfile
from pathlib import Path
import pytest

@pytest.fixture
def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]

@pytest.fixture
def tmp_out(tmp_path: Path) -> Path:
    return tmp_path / "out.xml"

@pytest.fixture
def sample_json_path(tmp_path: Path) -> Path:
    data = {
        "name": "root",  # nicht genutzt; wir benutzen als Liste unten
    }
    # Minimaler aber realistischer cucumber.json-Inhalt: Liste von Features
    payload = [
        {
            "name": "PDF generation",
            "uri": "classpath:features/generator/smoketests.feature",
            "tags": [{"name": "@kafka"}],
            "elements": [
                {
                    "type": "scenario",
                    "name": "PDF generation works",
                    "tags": [{"name": "@smoke"}],
                    "steps": [
                        {
                            "keyword": "Given ",
                            "name": "ensure that a delivery note does not exist",
                            "result": {"status": "passed", "duration": 1200000},  # ns -> 1.2ms
                        },
                        {
                            "keyword": "Then ",
                            "name": "verify that a PDF document was created",
                            "result": {
                                "status": "failed",
                                "duration": 4200000000,  # ns -> 4.2s
                                "error_message": "Expected: not null\n     but: was null",
                            },
                            # Altes Feld 'embeddings'
                            "embeddings": [
                                {
                                    "mime_type": "image/png",
                                    "data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAA==",
                                    "name": "screenshot",
                                },
                                {
                                    "mime_type": "text/plain",
                                    "data": "dGVzdCBsb2c=",  # base64("test log")
                                    "name": "log.txt",
                                },
                            ],
                            # Neues Feld 'attachments' (wird zusätzlich getestet)
                            "attachments": [
                                {
                                    "mediaType": "application/json",
                                    "body": '{"k":"v"}',
                                    "fileName": "payload.json"
                                }
                            ]
                        }
                    ],
                }
            ],
        }
    ]

    path = tmp_path / "cucumber.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path

@pytest.fixture
def templates_dir(tmp_path: Path) -> Path:
    tdir = tmp_path / "templates"
    tdir.mkdir(parents=True, exist_ok=True)

    (tdir / "page.xml.j2").write_text(
        """<ac:layout>
  <ac:layout-section ac:type="single">
    <ac:layout-cell>
      <h1>{{ title|x }}</h1>
      <p><em>Erstellt: {{ generated_at|x }}</em></p>
      {% include "summary_table.xml.j2" %}
      <h2>Features</h2>
      {% include "features_table.xml.j2" %}
      <h2>Details</h2>
      {% include "feature_details.xml.j2" %}
    </ac:layout-cell>
  </ac:layout-section>
</ac:layout>""", encoding="utf-8")

    (tdir / "summary_table.xml.j2").write_text(
        """<table><tbody>
<tr><th>Features</th><th>Szenarien</th><th>Passed</th><th>Failed</th><th>Skipped</th><th>Gesamtdauer</th></tr>
<tr>
<td>{{ totals.features }}</td><td>{{ totals.scenarios }}</td>
<td>{{ status_macro(true) }} {{ totals.passed }}</td>
<td>{{ status_macro(false) }} {{ totals.failed }}</td>
<td>{{ totals.skipped }}</td><td>{{ totals.duration|ms|x }}</td>
</tr>
</tbody></table>""", encoding="utf-8")

    (tdir / "features_table.xml.j2").write_text(
        """<table><tbody>
<tr><th>Status</th><th>Feature</th><th>Tags</th><th>Passed</th><th>Failed</th><th>Skipped</th><th>Dauer</th></tr>
{% for f in features -%}
<tr>
<td>{{ status_macro(f.failed == 0) }}</td>
<td>{{ f.name|x }}</td>
<td>{{ (f.tags|join(", "))|x }}</td>
<td>{{ f.passed }}</td>
<td>{{ f.failed }}</td>
<td>{{ f.skipped }}</td>
<td>{{ f.duration|ms|x }}</td>
</tr>
{%- endfor %}
</tbody></table>""", encoding="utf-8")

    (tdir / "feature_details.xml.j2").write_text(
        """{% for f in features %}
{% set scen_block %}{% include 'scenario_block.xml.j2' %}{% endset %}
{{ expand('Feature: ' ~ f.name, scen_block) }}
{% endfor %}""", encoding="utf-8")

    (tdir / "scenario_block.xml.j2").write_text(
        """{% for s in f.scenarios %}
{% set steps_tbl %}{% include 'steps_table.xml.j2' %}{% endset %}
{{ expand(s.name, steps_tbl) }}
{% endfor %}""", encoding="utf-8")

    (tdir / "steps_table.xml.j2").write_text(
        """<table><tbody>
<tr><th>Status</th><th>Step</th><th>Dauer</th><th>Fehler</th><th>Anhänge</th></tr>
{% for st in s.steps -%}
<tr>
  <td>{{ status_macro(st.status == 'passed') }}</td>
  <td>{{ st.text|x }}</td>
  <td>{{ st.duration|ms|x }}</td>
  <td>{% if st.error %}{{ code_block(st.error, 'text') }}{% else %}-{% endif %}</td>
  <td>
    {% if st.attachments %}
      <ul>
      {% for a in st.attachments %}
        <li>
          {% if a.is_image %}
            <ac:image><ri:attachment ri:filename="{{ a.fname|x }}"/></ac:image>
          {% else %}
            <ac:link><ri:attachment ri:filename="{{ a.fname|x }}"/><ac:plain-text-link-body><![CDATA[{{ a.title }}]]></ac:plain-text-link-body></ac:link>
          {% endif %}
        </li>
      {% endfor %}
      </ul>
    {% else %}–{% endif %}
  </td>
</tr>
{%- endfor %}
</tbody></table>""", encoding="utf-8")

    return tdir
