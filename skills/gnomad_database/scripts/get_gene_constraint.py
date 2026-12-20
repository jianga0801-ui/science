# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Fetches gene constraint metrics from gnomAD.

This script retrieves constraint metrics (pLI, LOEUF, etc.) for a given gene
from the gnomAD database using its GraphQL API. It enforces a rate limit
of 10 queries per minute to respect the API's usage policy.
"""

# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "science-skills-common",
# ]
# [tool.uv.sources]
# science-skills-common = { path = "../../science_skills_common" }
# ///

import argparse
import json
import os
import pathlib
import sys

try:
  from science_skills.science_skills_common import http_client
except ModuleNotFoundError:
  _repo_root = str(pathlib.Path(__file__).resolve().parents[3])
  sys.path.insert(0, _repo_root)
  try:
    from skills.science_skills_common import http_client
  finally:
    if sys.path and sys.path[0] == _repo_root:
      sys.path.pop(0)

try:
  import gnomad_query_normalizer
except ModuleNotFoundError:
  _path = str(pathlib.Path(__file__).resolve().parent)
  sys.path.insert(0, _path)
  try:
    import gnomad_query_normalizer
  finally:
    if sys.path and sys.path[0] == _path:
      sys.path.pop(0)

try:
  from science_skills.science_skills_common.errors import (
      SkillError,
      NetworkError,
      QueryError,
      RateLimitError,
      DataSourceError,
      skill_error_to_dict,
  )
except ModuleNotFoundError:
  import pathlib as _pathlib
  _err_path = str(_pathlib.Path(__file__).resolve().parents[3])
  sys.path.insert(0, _err_path)
  try:
    from skills.science_skills_common.errors import (
        SkillError,
        NetworkError,
        QueryError,
        RateLimitError,
        DataSourceError,
        skill_error_to_dict,
    )
  finally:
    if sys.path and sys.path[0] == _err_path:
      sys.path.pop(0)


# Respect 10 queries per minute requirement.
CLIENT = http_client.HttpClient("https://gnomad.broadinstitute.org", qps=0.1666)


def get_gene_constraint(
    gene_symbol: str,
    output_path: str,
):
  """Fetch gene constraint from gnomAD."""
  normalized = gnomad_query_normalizer.normalize_gnomad_gene_query(gene_symbol)
  gene_symbol = normalized.gene_symbol

  url = "https://gnomad.broadinstitute.org/api"
  query = """
  query($geneSymbol: String!, $referenceGenome: ReferenceGenomeId!) {
    gene(gene_symbol: $geneSymbol, reference_genome: $referenceGenome) {
      gene_id
      symbol
      gnomad_constraint {
        pli
        oe_lof
        oe_lof_lower
        oe_lof_upper
        oe_mis
        oe_mis_lower
        oe_mis_upper
      }
    }
  }
  """

  variables = {"geneSymbol": gene_symbol, "referenceGenome": "GRCh38"}

  response_data = CLIENT.fetch_json(
      url,
      method="POST",
      json_body={"query": query, "variables": variables},
  )
  result = json.dumps(response_data, indent=2)
  os.makedirs(os.path.dirname(output_path), exist_ok=True)
  with open(output_path, "w") as f:
    f.write(result)
    f.write("\n")


def _cli_main():
  """CLI entry point with SkillError handling."""
  parser = argparse.ArgumentParser(
      description="Fetch gene constraint from gnomAD"
  )
  parser.add_argument("--gene", required=True, help="Gene symbol (e.g. PCSK9)")
  parser.add_argument(
      "--output",
      "-o",
      required=True,
      help="Output file path. Prints to stdout if not specified.",
  )
  args = parser.parse_args()

  try:
    get_gene_constraint(args.gene, args.output)
  except SkillError as exc:
    print(json.dumps(skill_error_to_dict(exc), ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
  _cli_main()
