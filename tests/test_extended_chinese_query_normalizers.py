import importlib.util
import pathlib
import sys
import tempfile
import types
import unittest
from types import SimpleNamespace
from unittest import mock


ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_script_module(skill_dir: str, module_name: str):
  sys.path.insert(0, str(ROOT))
  sys.modules.setdefault("dotenv", mock.MagicMock())
  from skills.science_skills_common import errors, http_client

  science_pkg = sys.modules.setdefault(
      "science_skills", types.ModuleType("science_skills")
  )
  common_pkg = sys.modules.setdefault(
      "science_skills.science_skills_common",
      types.ModuleType("science_skills.science_skills_common"),
  )
  common_pkg.http_client = http_client
  common_pkg.errors = errors
  science_pkg.science_skills_common = common_pkg
  scripts_dir = ROOT / "skills" / skill_dir / "scripts"
  path = scripts_dir / f"{module_name}.py"
  spec = importlib.util.spec_from_file_location(module_name, path)
  module = importlib.util.module_from_spec(spec)
  sys.modules[module_name] = module
  try:
    spec.loader.exec_module(module)
    return module
  finally:
    if sys.path and sys.path[0] == str(ROOT):
      sys.path.pop(0)


class ExtendedChineseNormalizerTest(unittest.TestCase):
  def setUp(self):
    self._original_modules = dict(sys.modules)

  def tearDown(self):
    for key in list(sys.modules.keys()):
      if key not in self._original_modules:
        del sys.modules[key]
      else:
        sys.modules[key] = self._original_modules[key]

  def test_ensembl_normalizer_extracts_gene_species_and_empty_input(self):
    normalizer = _load_script_module(
        "ensembl_database", "ensembl_query_normalizer"
    )

    simple = normalizer.normalize_ensembl_gene_query("查询人类TP53基因")
    ambiguous = normalizer.normalize_ensembl_gene_query("小鼠 BRCA1 同源基因")
    empty = normalizer.normalize_ensembl_gene_query("   ")

    self.assertEqual(simple.query, "TP53")
    self.assertEqual(simple.species, "human")
    self.assertEqual(ambiguous.query, "BRCA1")
    self.assertEqual(ambiguous.species, "mouse")
    self.assertFalse(empty.changed)
    self.assertEqual(empty.query, "")

  def test_ensembl_resolve_gene_uses_normalized_symbol(self):
    ensembl_api = _load_script_module("ensembl_database", "ensembl_api")
    captured = {}

    class FakeClient:
      def fetch_json(self, url, **kwargs):
        captured["url"] = url
        return {
            "id": "ENSG00000141510",
            "biotype": "protein_coding",
            "seq_region_name": "17",
            "start": 1,
            "end": 2,
            "strand": 1,
        }

    with tempfile.NamedTemporaryFile(delete=False) as out:
      args = SimpleNamespace(
          query="查询人类TP53基因",
          species=None,
          assembly=None,
          output=out.name,
      )
    with mock.patch.object(ensembl_api, "_CLIENT_REGULAR", FakeClient()):
      ensembl_api.cmd_resolve_gene(args)

    self.assertIn("/lookup/symbol/human/TP53?expand=0", captured["url"])

  def test_chembl_normalizer_maps_drug_target_and_empty_input(self):
    normalizer = _load_script_module("chembl_database", "chembl_query_normalizer")

    simple = normalizer.normalize_chembl_query("阿司匹林活性")
    ambiguous = normalizer.normalize_chembl_query("EGFR 抑制剂")
    empty = normalizer.normalize_chembl_query("")

    self.assertEqual(simple.query, "Aspirin")
    self.assertIn("drug_aspirin", simple.applied_rules)
    self.assertIn("EGFR", ambiguous.query)
    self.assertIn("inhibitor", ambiguous.query)
    self.assertFalse(empty.changed)

  def test_chembl_search_uses_normalized_query(self):
    chembl_api = _load_script_module("chembl_database", "chembl_api")
    captured = {}

    def fake_make_request(url):
      captured["url"] = url
      return {"molecules": []}

    args = SimpleNamespace(
        command="molecule",
        id=None,
        ids=None,
        search="阿司匹林",
        filter=None,
        limit=5,
        offset=None,
        output="unused.json",
    )

    with mock.patch.object(chembl_api, "_make_request", fake_make_request):
      with mock.patch.object(chembl_api, "_write_json"):
        chembl_api.cmd_generic(args)

    self.assertIn("q=Aspirin", captured["url"])
    self.assertNotIn("阿司匹林", captured["url"])

  def test_clinvar_normalizer_builds_entrez_query(self):
    normalizer = _load_script_module("clinvar_database", "clinvar_query_normalizer")

    simple = normalizer.normalize_clinvar_query("BRCA1 致病变异")
    ambiguous = normalizer.normalize_clinvar_query("乳腺癌 TP53 可能致病")
    empty = normalizer.normalize_clinvar_query(" ")

    self.assertIn("BRCA1[gene]", simple.query)
    self.assertIn("pathogenic[clinical_significance]", simple.query)
    self.assertIn("breast cancer", ambiguous.query)
    self.assertIn("likely pathogenic[clinical_significance]", ambiguous.query)
    self.assertFalse(empty.changed)

  def test_clinvar_client_normalizes_count_query(self):
    clinvar_api = _load_script_module("clinvar_database", "clinvar_api")
    client = clinvar_api.ClinVarClient()
    captured = {}

    def fake_request(endpoint, params):
      captured["params"] = params
      return clinvar_api._Response(
          200, b'{"esearchresult": {"count": "3"}}'
      )

    with mock.patch.object(client, "_request", fake_request):
      self.assertEqual(client.count_variants("BRCA1 致病变异"), 3)

    self.assertIn("BRCA1[gene]", captured["params"]["term"])
    self.assertNotRegex(captured["params"]["term"], r"[\u4e00-\u9fff]")

  def test_dbsnp_normalizer_extracts_rsid_hgvs_and_empty_input(self):
    normalizer = _load_script_module("dbsnp_database", "dbsnp_query_normalizer")

    simple = normalizer.normalize_dbsnp_rsid("查询 rs121918506")
    ambiguous = normalizer.normalize_dbsnp_hgvs("HGVS 表达式 NC_000017.11:g.43071077C>T")
    empty = normalizer.normalize_dbsnp_rsid("")

    self.assertEqual(simple.query, "rs121918506")
    self.assertEqual(ambiguous.query, "NC_000017.11:g.43071077C>T")
    self.assertFalse(empty.changed)

  def test_dbsnp_get_variant_uses_normalized_rsid(self):
    dbsnp_cli = _load_script_module("dbsnp_database", "dbsnp_cli")
    captured = {}

    def fake_fetch_json(url, **kwargs):
      captured["url"] = url
      return {"refsnp_id": "121918506", "primary_snapshot_data": {}}

    args = SimpleNamespace(
        rsid="查询 rs121918506",
        assembly="GCF_000001405.40",
        full=True,
        output="unused.json",
    )

    with mock.patch.object(dbsnp_cli, "_fetch_json", fake_fetch_json):
      with mock.patch.object(dbsnp_cli, "_write_output"):
        dbsnp_cli.cmd_get_variant(args)

    self.assertTrue(captured["url"].endswith("/refsnp/121918506"))

  def test_gnomad_normalizer_extracts_gene_consequence_and_empty_input(self):
    normalizer = _load_script_module("gnomad_database", "gnomad_query_normalizer")

    simple = normalizer.normalize_gnomad_gene_query("PCSK9 罕见错义变异")
    ambiguous = normalizer.normalize_gnomad_gene_query("BRCA1 LoF 约束")
    empty = normalizer.normalize_gnomad_gene_query(" ")

    self.assertEqual(simple.gene_symbol, "PCSK9")
    self.assertEqual(simple.consequence, "missense")
    self.assertEqual(ambiguous.gene_symbol, "BRCA1")
    self.assertEqual(ambiguous.consequence, "pLoF")
    self.assertFalse(empty.changed)

  def test_gnomad_search_gene_uses_normalized_gene_and_consequence(self):
    search_variants = _load_script_module(
        "gnomad_database", "search_variants"
    )
    captured = {}

    class FakeClient:
      def fetch_json(self, url, **kwargs):
        captured["variables"] = kwargs["json_body"]["variables"]
        return {
            "data": {
                "gene": {
                    "variants": [
                        {"variant_id": "1-1-A-G", "consequence": "missense_variant"},
                        {"variant_id": "1-2-A-T", "consequence": "synonymous_variant"},
                    ]
                }
            }
        }

    with tempfile.TemporaryDirectory() as temp_dir:
      out = pathlib.Path(temp_dir) / "out.json"
      with mock.patch.object(search_variants, "CLIENT", FakeClient()):
        search_variants.search_variants_gene(
            "PCSK9 罕见错义变异", "", "gnomad_r4", str(out)
        )
      data = out.read_text(encoding="utf-8")

    self.assertEqual(captured["variables"]["geneSymbol"], "PCSK9")
    self.assertIn("missense_variant", data)
    self.assertNotIn("synonymous_variant", data)

  def test_alphafold_normalizer_extracts_uniprot_and_empty_input(self):
    normalizer = _load_script_module(
        "alphafold_database_fetch_and_analyze",
        "alphafold_query_normalizer",
    )

    simple = normalizer.normalize_alphafold_uniprot_query("下载 TP53 蛋白 P04637 结构")
    ambiguous = normalizer.normalize_alphafold_uniprot_query("P53 蛋白")
    empty = normalizer.normalize_alphafold_uniprot_query("")

    self.assertEqual(simple.query, "P04637")
    self.assertEqual(ambiguous.query, "P04637")
    self.assertFalse(empty.changed)

  def test_alphafold_fetch_structure_uses_normalized_uniprot_id(self):
    fetch_structure = _load_script_module(
        "alphafold_database_fetch_and_analyze", "fetch_structure"
    )
    captured = {}

    class FakeClient:
      def fetch_json(self, url):
        captured["api_url"] = url
        return [{
            "uniprotAccession": "P04637",
            "sequenceEnd": 393,
            "cifUrl": "https://example.test/P04637.cif",
            "paeDocUrl": "https://example.test/P04637.json",
        }]

      def fetch_bytes(self, url):
        return b"data"

    with tempfile.TemporaryDirectory() as temp_dir:
      with mock.patch.object(fetch_structure, "CLIENT", FakeClient()):
        result = fetch_structure.fetch_structure("下载 TP53 蛋白 P04637 结构", temp_dir)

    self.assertTrue(captured["api_url"].endswith("/P04637"))
    self.assertEqual(result["uniprot_id"], "P04637")

  def test_openfda_url_builder_encodes_query_parameters(self):
    openfda_query = _load_script_module("openfda_database", "openfda_query")

    url = openfda_query._build_url(
        category="drug",
        endpoint="event",
        search='patient.drug.medicinalproduct:"ASPIRIN & caffeine"',
        sort="receivedate:desc",
        api_key="FDA SECRET+VALUE",
    )

    self.assertIn(
        "search=patient.drug.medicinalproduct%3A%22ASPIRIN+%26+caffeine%22",
        url,
    )
    self.assertIn("sort=receivedate%3Adesc", url)
    self.assertIn("api_key=FDA+SECRET%2BVALUE", url)
    self.assertNotIn("ASPIRIN & caffeine", url)


if __name__ == "__main__":
  unittest.main()
