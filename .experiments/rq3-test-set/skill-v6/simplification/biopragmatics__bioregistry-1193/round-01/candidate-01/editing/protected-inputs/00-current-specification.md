Semi-automated literature curation: TSV dataset, relevance enum, and FURNA PDB provider

## API contracts
- Module `bioregistry.curation.literature`: public names are exactly `CurationRelevance` and `COLUMNS`, listed in its public-names list.
- `COLUMNS`: list of seven strings in this order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes. The pr_added entry has the trailing comment "links back to the PR where curations were done".
- `CurationRelevance`: enum class subclassing str and enum.Enum; members in this order, values auto-generated: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other.
- `constants.CURATED_PAPERS_PATH`: path, DATA_DIRECTORY joined with `curated_papers.tsv`; placed after CONTEXTS_PATH.
- Reuse existing `ORCID_PATTERN` from constants; do not redefine.

## Data model
- `src/bioregistry/data/curated_papers.tsv`: UTF-8, tab-separated, no quoting; empty cells are empty strings.
- Header: COLUMNS names, tab-separated, in COLUMNS order; then 20 data rows in the table order below.
- orcid is 0009-0009-5240-7463 on every row. pr_added is 1193 on the first two rows only, empty otherwise.
- relevancy_type stores CurationRelevance member names, not values.

| pmid | relevant | date_curated | relevancy_type | pr_added | notes |
|---|---|---|---|---|---|
| 39104285 | 1 | 2024-09-24 | new_provider | 1193 | Provider for UniProt IDs, issue with curation due to multiple URI formats depending on plant species |
| 39074139 | 1 | 2024-09-24 | new_provider | 1193 | Resolver for PDB IDs |
| 39014503 | 0 | 2024-09-25 | no_website | | |
| 39047988 | 0 | 2024-09-25 | irrelevant_other | | |
| 39115390 | 0 | 2024-09-26 | irrelevant_other | | |
| 39095357 | 0 | 2024-09-26 | irrelevant_other | | |
| 39084442 | 0 | 2024-09-27 | not_identifiers_resource | | |
| 38991851 | 1 | 2024-09-28 | unclear | | identifiers for sharing, retrieving, and validating sample metadata. Unclear if this should be curated as a prefix, provider or a separate registry |
| 38991828 | 0 | 2024-09-28 | irrelevant_other | | |
| 39049520 | 0 | 2024-09-30 | not_identifiers_resource | | |
| 39104826 | 1 | 2024-10-01 | existing | | Already present in the bioregistry as a provider for mesh prefix |
| 39050757 | 0 | 2024-10-01 | irrelevant_other | | |
| 39064021 | 0 | 2024-10-01 | irrelevant_other | | |
| 39028894 | 0 | 2024-10-04 | not_identifiers_resource | | |
| 39044201 | 0 | 2024-10-04 | not_identifiers_resource | | Potential resource for rare diseases identifiers, but not identifier information |
| 39088253 | 0 | 2024-10-05 | irrelevant_other | | |
| 39119155 | 0 | 2024-10-05 | irrelevant_other | | |
| 39005357 | 0 | 2024-10-05 | irrelevant_other | | |
| 39044130 | 0 | 2024-10-05 | irrelevant_other | | |
| 39010878 | 0 | 2024-10-05 | irrelevant_other | | |

- `src/bioregistry/data/bioregistry.json`, pdb resource: new key `providers` between `prefixcommons` and `publications`; value is a JSON array of exactly one provider object.
- The provider object has all of these keys, sorted alphabetically: code `furna`; description "FURNA (Functions of RNAs) is a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB)."; homepage `https://seq2fun.dcmb.med.umich.edu/furna/`; name `furna`; publications; uri_format `https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1`.
- Provider `publications` is a JSON array of one object, not a bare object: doi `10.1371/journal.pbio.3002476`; pmc `PMC11309384`; pubmed string `"39074139"`; title "FURNA: A database for functional annotations of RNA structures"; year integer 2024.
- Keep file formatting: sorted keys, indent 2, ensure_ascii false, no trailing newline; change nothing else.

## Module architecture
- `src/bioregistry/curation/literature.py`: new; holds COLUMNS and CurationRelevance.
- `src/bioregistry/constants.py`: add CURATED_PAPERS_PATH.
- `src/bioregistry/data/curated_papers.tsv`: new.
- `src/bioregistry/curation/curated_papers.csv`: delete.
- `src/bioregistry/data/bioregistry.json`: pdb `providers` entry.
- `docs/source/curation.rst`: new automodapi section.
- `tests/test_curated_papers.py`: new.

## Implementation constraints
- literature.py imports only `enum`; no other import.
- Create or modify only the seven paths above; no other files, including at the repository root.
- Delete curated_papers.csv; do not append to it or keep a copy.
- furna goes only under pdb `providers`: no new top-level resource, no `provides` key, no `pubmed_id` key.
- Change no existing entries or constants beyond those listed.
- Format new Python files with Black, line length 100 (pyproject.toml); no line may exceed 100 characters, so wrap long assertion calls.

## Documentation
- literature.py module docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- CurationRelevance docstring: "An enumeration for curation relevance."
- Each member gets a `#:` comment line directly above it:
  - new_prefix: A resource for new primary identifiers
  - new_provider: A resolver for existing identifiers
  - new_publication: A new publication for an existing prefix
  - not_identifiers_resource: A database, but not for identifier information
  - no_website: Paper suggestive of a new database, but no link to website provided
  - existing: An existing entry in the bioregistry
  - unclear: Not clear how to curate in the bioregistry, follow up discussion required
  - irrelevant_other: Completely unrelated information
- tests/test_curated_papers.py module docstring: "Test for checking the integrity of the curated_papers TSV file."
- Test docstrings: class TestTSV "Tests for curated_papers tsv file."; setUp "Set up the test case."; validate_row "Validate a single row from the TSV file."; test_tsv_file "Tests all rows in TSV file are valid."
- `docs/source/curation.rst`: after the bulk_import automodapi line, one blank line, then title "Semi-automated Literature Curation", then underline of 34 hyphens on the next line, then `.. automodapi:: bioregistry.curation.literature` on the line directly after the underline. No blank line between underline and directive.

## Test requirements
- File `tests/test_curated_papers.py`: class `TestTSV` subclassing unittest.TestCase; methods setUp, validate_row(row), test_tsv_file.
- Imports exactly: csv; unittest; datetime from datetime; CURATED_PAPERS_PATH and ORCID_PATTERN from bioregistry.constants; COLUMNS and CurationRelevance from bioregistry.curation.literature. Do not import `re`.
- setUp: `self.relevancy_types` = set of CurationRelevance member names.
- test_tsv_file: open CURATED_PAPERS_PATH for reading; csv.DictReader with tab delimiter; enumerate from 1; for each row, subTest with row=row number and data=row; call validate_row on the data.
- validate_row checks:
  - every COLUMNS name is a key of the row.
  - pmid: isdigit; msg "PubMed identifier should be an integer".
  - pr_added: when non-empty, isdigit; msg "Pull Request should be an integer".
  - relevant: value is "0" or "1".
  - relevancy_type: value is in self.relevancy_types.
  - orcid: assertRegex against ORCID_PATTERN.
  - notes: when notes is not None, assert it does not start or end with a double quote. Never assert notes is not None; rows with fewer fields must not fail.
  - date_curated: strptime with "%Y-%m-%d"; on ValueError, fail with "date_curated should follow format YYYY-MM-DD".
- Omit the commented-out prefix check.
- Do not edit or delete existing tests.
