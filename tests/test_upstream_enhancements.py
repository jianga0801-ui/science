"""Regression tests for selectively integrated upstream v1.0.4-v1.4.0 fixes and new skills."""

from __future__ import annotations

import gzip
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

from skills.science_skills_common import http_client


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_module(rel_path: str, module_name: str):
  path = REPO_ROOT / rel_path
  spec = importlib.util.spec_from_file_location(module_name, path)
  assert spec is not None and spec.loader is not None
  module = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(module)
  return module


class UpstreamEnhancementsTest(unittest.TestCase):
  def test_pubchem_resolve_inchi_uses_post_and_query_prepends_pug(self):
    pubchem = _load_module(
        "skills/pubchem_database/scripts/pubchem_api.py",
        "test_pubchem_api_mod",
    )
    calls = []

    def fake_make_request(url, *, method="GET", data=None):
      calls.append((url, method, data))
      return {"ok": True}

    with mock.patch.object(pubchem, "make_request", side_effect=fake_make_request):
      res = pubchem.resolve(inchi="InChI=1S/CH4/h1H4")
      pubchem.query("compound/cid/2244/cids/JSON")

    self.assertEqual(res["identifiers"], {"ok": True})
    self.assertEqual(calls[0][1], "POST")
    self.assertIn("/pug/compound/inchi/cids/JSON", calls[0][0])
    self.assertIn(b"inchi=InChI", calls[0][2])
    self.assertEqual(calls[1][1], "POST")
    self.assertIn("/pug/compound/cid/2244/cids/JSON", calls[2][0])

  def test_hpa_uses_unified_latest_base_url(self):
    hpa = _load_module(
        "skills/human_protein_atlas_database/scripts/hpa_cli.py",
        "test_hpa_cli_mod",
    )
    self.assertEqual(hpa.BASE_URL, "https://www.proteinatlas.org/")
    self.assertFalse(hasattr(hpa, "BASE_URL_XML"))

  def test_ncbi_eutils_get_decompresses_gzip_payload(self):
    ncbi = _load_module(
        "skills/ncbi_sequence_fetch/scripts/ncbi_fetch.py",
        "test_ncbi_fetch_mod",
    )
    gz_fasta = gzip.compress(b">seq1\nMKTLL\n")
    fake_resp = http_client.HttpResponse(
        data=gz_fasta,
        status_code=200,
        headers={},
        url="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
    )
    fake_client = mock.Mock()
    fake_client.fetch.return_value = fake_resp
    with mock.patch.object(ncbi, "get_api_client", return_value=fake_client):
      text = ncbi._eutils_get("efetch.fcgi", {"db": "protein", "id": "1"})

    self.assertEqual(text, ">seq1\nMKTLL\n")

  def test_biorxiv_page_size_constant(self):
    biorxiv = _load_module(
        "skills/literature_search_biorxiv/scripts/search_by_dates.py",
        "test_biorxiv_dates_mod",
    )
    self.assertEqual(biorxiv.BIORXIV_PAGE_SIZE, 30)

  def test_opentargets_has_clinical_stages_and_disease_drugs_command(self):
    ot = _load_module(
        "skills/opentargets_database/scripts/query_opentargets.py",
        "test_opentargets_mod",
    )
    self.assertEqual(
        ot.CLINICAL_STAGES,
        ["PHASE_0", "PHASE_1", "PHASE_2", "PHASE_3", "APPROVAL"],
    )
    with tempfile.TemporaryDirectory() as tmp:
      out_file = pathlib.Path(tmp) / "drugs.json"
      fake_payload = {
          "data": {
              "disease": {
                  "id": "MONDO_0006823",
                  "name": "Example",
                  "drugAndClinicalCandidates": {
                      "count": 2,
                      "rows": [
                          {"maxClinicalStage": "PHASE_1", "drug": {"id": "CHEMBL1"}},
                          {"maxClinicalStage": "APPROVAL", "drug": {"id": "CHEMBL2"}},
                      ],
                  },
              }
          }
      }
      with (
          mock.patch.object(ot._CLIENT, "fetch_json", return_value=fake_payload),
          mock.patch.object(
              sys,
              "argv",
              [
                  "query_opentargets.py",
                  "--output",
                  str(out_file),
                  "get-disease-drugs",
                  "MONDO_0006823",
                  "--min-stage",
                  "PHASE_3",
              ],
          ),
      ):
        ot._run()

      result = json.loads(out_file.read_text(encoding="utf-8"))
      rows = result["disease"]["drugAndClinicalCandidates"]["rows"]
      self.assertEqual(len(rows), 1)
      self.assertEqual(rows[0]["drug"]["id"], "CHEMBL2")

  def test_alphagenome_resolve_ontology_fuzzy_match(self):
    mod = _load_module(
        "skills/alphagenome_single_variant_analysis/scripts/resolve_ontology_terms.py",
        "test_ag_ontology_mod",
    )
    mapping = {
        "UBERON:0000955": {
            "biosample": {"name": "brain cortex", "type": "tissue"},
            "assays": {"RNA_SEQ": {}},
        }
    }
    # Misspelled 'cortx' should still match via difflib fuzzy matching
    hits = mod.search_ontology("cortx", mapping)
    self.assertEqual(len(hits), 1)
    self.assertEqual(hits[0]["curie"], "UBERON:0000955")

  def test_credentials_skill_has_powershell_and_bash_and_no_legacy_notices(self):
    creds = (REPO_ROOT / "skills/credentials/SKILL.md").read_text(encoding="utf-8")
    self.assertIn("Select-String", creds)
    self.assertIn("Read-Host", creds)
    self.assertIn("grep -sq", creds)

    for skill_md in (REPO_ROOT / "skills").glob("*/SKILL.md"):
      txt = skill_md.read_text(encoding="utf-8")
      self.assertNotIn("LICENSE_NOTIFICATION.txt", txt, str(skill_md))
      self.assertNotIn("publisher: google", txt, str(skill_md))

  def test_citations_and_new_skills_present(self):
    bibs = list((REPO_ROOT / "skills").glob("*/references/citation.bib"))
    self.assertGreaterEqual(len(bibs), 34)
    for skill in (
        "credentials",
        "alphagenome_variant_impact_score",
        "alphagenome_atlas_website_links",
        "predictingthepast",
    ):
      self.assertTrue((REPO_ROOT / "skills" / skill / "SKILL.md").is_file(), skill)
      self.assertTrue((REPO_ROOT / "skills" / skill / "metadata.json").is_file(), skill)


if __name__ == "__main__":
  unittest.main()
