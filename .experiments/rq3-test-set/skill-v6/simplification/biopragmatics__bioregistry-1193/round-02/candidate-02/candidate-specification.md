Literature curation and FURNA provider

## API contracts
- `bioregistry.curation.literature` public names are `CurationRelevance` and `COLUMNS`.
- `COLUMNS`: seven strings in order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes. Comment on pr_added: "links back to the PR where curations were done".
- `CurationRelevance`: subclasses str and enum.Enum; auto values; members in order: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other.
- `constants.CURATED_PAPERS_PATH`: DATA_DIRECTORY joined with `curated_papers.tsv`, after CONTEXTS_PATH.
- Reuse `ORCID_PATTERN`.

## Data model
- `src/bioregistry/data/curated_papers.tsv`: UTF-8, tab-separated, unquoted, empty cells as empty strings. Header is COLUMNS, then 20 rows in table order.
- orcid is 0009-0009-5240-7463 on every row; pr_added is 1193 on the first two rows only; relevancy_type stores member names.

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

- `src/bioregistry/data/bioregistry.json`: pdb gains `providers` between `prefixcommons` and `publications`, holding one provider object with keys sorted alphabetically:
  - code and name `furna`; homepage `https://seq2fun.dcmb.med.umich.edu/furna/`; uri_format `https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1`.
  - description: "FURNA (Functions of RNAs) is a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB)."
  - publications: one object with doi `10.1371/journal.pbio.3002476`; pmc `PMC11309384`; pubmed string `"39074139"`; title "FURNA: A database for functional annotations of RNA structures"; year integer 2024.
- Format: sorted keys, indent 2, ensure_ascii false, no trailing newline.

## Module architecture
- New: `src/bioregistry/curation/literature.py`, `src/bioregistry/data/curated_papers.tsv`.
- Delete `src/bioregistry/curation/curated_papers.csv`.

## Implementation constraints
- literature.py imports only `enum`.
- furna goes only under pdb `providers`: no new top-level resource, `provides` key, or `pubmed_id` key.
- Change no other entries. Use Black, line length 100.

## Documentation
- literature.py module docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- CurationRelevance docstring: "An enumeration for curation relevance."
- Each member gets a `#:` comment:
  - new_prefix: A resource for new primary identifiers
  - new_provider: A resolver for existing identifiers
  - new_publication: A new publication for an existing prefix
  - not_identifiers_resource: A database, but not for identifier information
  - no_website: Paper suggestive of a new database, but no link to website provided
  - existing: An existing entry in the bioregistry
  - unclear: Not clear how to curate in the bioregistry, follow up discussion required
  - irrelevant_other: Completely unrelated information
- Test docstrings: module "Test for checking the integrity of the curated_papers TSV file."; TestTSV "Tests for curated_papers tsv file."; setUp "Set up the test case."; validate_row "Validate a single row from the TSV file."; test_tsv_file "Tests all rows in TSV file are valid."
- `docs/source/curation.rst`: after the bulk_import automodapi block, add title "Semi-automated Literature Curation", a 34-hyphen underline, then `.. automodapi:: bioregistry.curation.literature`.

## Test requirements
- `tests/test_curated_papers.py`: `TestTSV(unittest.TestCase)` with methods setUp, validate_row(row), test_tsv_file.
- Imports: csv; unittest; datetime from datetime; CURATED_PAPERS_PATH and ORCID_PATTERN from bioregistry.constants; COLUMNS and CurationRelevance from bioregistry.curation.literature. No `re`.
- setUp: `self.relevancy_types` holds CurationRelevance member names.
- test_tsv_file: csv.DictReader on CURATED_PAPERS_PATH, tab delimiter; enumerate rows from 1; subTest per row labeled with row number and data; call validate_row.
- validate_row checks:
  - every COLUMNS name is a row key.
  - pmid: isdigit; message "PubMed identifier should be an integer".
  - pr_added: when non-empty, isdigit; message "Pull Request should be an integer".
  - relevant: "0" or "1".
  - relevancy_type: in self.relevancy_types.
  - orcid: assertRegex against ORCID_PATTERN.
  - notes: when not None, must not start or end with a double quote; short rows must not fail.
  - date_curated: strptime "%Y-%m-%d"; on ValueError, fail with "date_curated should follow format YYYY-MM-DD".
- Do not edit existing tests.
