Semi-automated literature curation

## API contracts
- `bioregistry.curation.literature` public names: exactly `CurationRelevance` and `COLUMNS`.
- `COLUMNS`: seven strings in order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes. pr_added has the trailing comment "links back to the PR where curations were done".
- `CurationRelevance`: subclasses str and enum.Enum with auto-generated values; members in Documentation order.
- `constants.CURATED_PAPERS_PATH`: DATA_DIRECTORY joined with `curated_papers.tsv`, after CONTEXTS_PATH.
- Reuse `ORCID_PATTERN`; do not redefine it.

## Data model
- `src/bioregistry/data/curated_papers.tsv`: UTF-8, tab-separated, unquoted; empty cells are empty strings. Header is COLUMNS, then rows in table order.
- orcid is 0009-0009-5240-7463 on every row; relevancy_type stores member names.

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

## Bioregistry data
- `src/bioregistry/data/bioregistry.json`: the pdb resource gains `providers` between `prefixcommons` and `publications`: one provider object.
- Provider keys: code `furna`; description "FURNA (Functions of RNAs) is a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB)."; homepage `https://seq2fun.dcmb.med.umich.edu/furna/`; name `furna`; publications; uri_format `https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1`.
- `publications`: one object: doi `10.1371/journal.pbio.3002476`; pmc `PMC11309384`; pubmed string `"39074139"`; title "FURNA: A database for functional annotations of RNA structures"; year integer 2024.
- JSON: sorted keys, indent 2, ensure_ascii false, no trailing newline.

## Implementation constraints
- Delete `src/bioregistry/curation/curated_papers.csv`; do not copy it.
- literature.py imports only `enum`.
- furna goes only under pdb `providers`: no new top-level resource, `provides` key, or `pubmed_id` key.
- Change no other entries or constants. Format new Python with Black (line length 100).

## Documentation
- literature.py module docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- CurationRelevance docstring: "An enumeration for curation relevance."
- Member `#:` comments:
  - new_prefix: A resource for new primary identifiers
  - new_provider: A resolver for existing identifiers
  - new_publication: A new publication for an existing prefix
  - not_identifiers_resource: A database, but not for identifier information
  - no_website: Paper suggestive of a new database, but no link to website provided
  - existing: An existing entry in the bioregistry
  - unclear: Not clear how to curate in the bioregistry, follow up discussion required
  - irrelevant_other: Completely unrelated information
- Test docstrings: module "Test for checking the integrity of the curated_papers TSV file."; TestTSV "Tests for curated_papers tsv file."; setUp "Set up the test case."; validate_row "Validate a single row from the TSV file."; test_tsv_file "Tests all rows in TSV file are valid."
- `docs/source/curation.rst`: after the bulk_import automodapi line and a blank line, add title "Semi-automated Literature Curation", a 34-hyphen underline, then `.. automodapi:: bioregistry.curation.literature`.

## Test requirements
- `tests/test_curated_papers.py`: class `TestTSV` (unittest.TestCase) with setUp, validate_row(row), test_tsv_file.
- Imports: csv; unittest; datetime from datetime; CURATED_PAPERS_PATH and ORCID_PATTERN from bioregistry.constants; COLUMNS and CurationRelevance from bioregistry.curation.literature. Do not import `re`.
- setUp: `self.relevancy_types` holds the CurationRelevance member names.
- test_tsv_file: csv.DictReader over CURATED_PAPERS_PATH, tab delimiter; number rows from 1; wrap each row in subTest with its number and data; call validate_row.
- validate_row checks:
  - every COLUMNS name is a row key.
  - pmid: isdigit; message "PubMed identifier should be an integer".
  - pr_added: when non-empty, isdigit; message "Pull Request should be an integer".
  - relevant: "0" or "1".
  - relevancy_type: in self.relevancy_types.
  - orcid: assertRegex against ORCID_PATTERN.
  - notes: when present, must not start or end with a double quote; never assert it is not None.
  - date_curated: strptime "%Y-%m-%d"; on ValueError, fail with "date_curated should follow format YYYY-MM-DD".
- Omit the commented-out prefix check; do not edit existing tests.
