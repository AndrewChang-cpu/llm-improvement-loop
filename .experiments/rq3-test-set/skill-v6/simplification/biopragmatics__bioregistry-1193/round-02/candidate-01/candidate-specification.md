Semi-automated literature curation: TSV dataset, relevance enum, and FURNA PDB provider

## API contracts
- Module `bioregistry.curation.literature` exports exactly `CurationRelevance` and `COLUMNS`.
- `COLUMNS`: ordered strings: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes. Comment pr_added: "links back to the PR where curations were done".
- `CurationRelevance`: str and enum.Enum subclass with auto-generated values; members in order: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other.
- `constants.CURATED_PAPERS_PATH`: DATA_DIRECTORY joined with `curated_papers.tsv`, placed after CONTEXTS_PATH.
- Reuse existing `ORCID_PATTERN`; do not redefine it.

## Data model
- `src/bioregistry/data/curated_papers.tsv`: UTF-8, tab-separated, unquoted; empty cells are empty strings. Header: COLUMNS names; then 20 rows in this order:

pmid | relevant | date_curated | relevancy_type | pr_added | notes
---|---|---|---|---|---
39104285 | 1 | 2024-09-24 | new_provider | 1193 | Provider for UniProt IDs, issue with curation due to multiple URI formats depending on plant species
39074139 | 1 | 2024-09-24 | new_provider | 1193 | Resolver for PDB IDs
39014503 | 0 | 2024-09-25 | no_website | |
39047988 | 0 | 2024-09-25 | irrelevant_other | |
39115390 | 0 | 2024-09-26 | irrelevant_other | |
39095357 | 0 | 2024-09-26 | irrelevant_other | |
39084442 | 0 | 2024-09-27 | not_identifiers_resource | |
38991851 | 1 | 2024-09-28 | unclear | | identifiers for sharing, retrieving, and validating sample metadata. Unclear if this should be curated as a prefix, provider or a separate registry
38991828 | 0 | 2024-09-28 | irrelevant_other | |
39049520 | 0 | 2024-09-30 | not_identifiers_resource | |
39104826 | 1 | 2024-10-01 | existing | | Already present in the bioregistry as a provider for mesh prefix
39050757 | 0 | 2024-10-01 | irrelevant_other | |
39064021 | 0 | 2024-10-01 | irrelevant_other | |
39028894 | 0 | 2024-10-04 | not_identifiers_resource | |
39044201 | 0 | 2024-10-04 | not_identifiers_resource | | Potential resource for rare diseases identifiers, but not identifier information
39088253 | 0 | 2024-10-05 | irrelevant_other | |
39119155 | 0 | 2024-10-05 | irrelevant_other | |
39005357 | 0 | 2024-10-05 | irrelevant_other | |
39044130 | 0 | 2024-10-05 | irrelevant_other | |
39010878 | 0 | 2024-10-05 | irrelevant_other | |

- orcid is 0009-0009-5240-7463 on every row; relevancy_type holds member names, not values.
- `src/bioregistry/data/bioregistry.json`: the pdb resource gains a `providers` array (between `prefixcommons` and `publications`) with one provider object:
  - code `furna`; name `furna`; homepage `https://seq2fun.dcmb.med.umich.edu/furna/`; uri_format `https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1`; description "FURNA (Functions of RNAs) is a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB)."
  - publications: one object with doi `10.1371/journal.pbio.3002476`, pmc `PMC11309384`, pubmed string `"39074139"`, title "FURNA: A database for functional annotations of RNA structures", and integer year 2024.
- Format: sorted keys, indent 2, ensure_ascii false, no trailing newline.

## Module architecture
- New: `src/bioregistry/curation/literature.py`, `src/bioregistry/data/curated_papers.tsv`, `tests/test_curated_papers.py`.
- Modified: `src/bioregistry/constants.py`, `src/bioregistry/data/bioregistry.json`, `docs/source/curation.rst`.
- Deleted: `src/bioregistry/curation/curated_papers.csv`; do not copy it.

## Implementation constraints
- `literature.py` imports only `enum`.
- Add furna only under pdb `providers`: no new top-level resource, `provides` key, or `pubmed_id` key.
- Change no other entries or constants.
- Format new Python with Black, line length 100.

## Documentation
- `literature.py` module docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- `CurationRelevance` docstring: "An enumeration for curation relevance."
- Each member's `#:` comment:
  - new_prefix: A resource for new primary identifiers
  - new_provider: A resolver for existing identifiers
  - new_publication: A new publication for an existing prefix
  - not_identifiers_resource: A database, but not for identifier information
  - no_website: Paper suggestive of a new database, but no link to website provided
  - existing: An existing entry in the bioregistry
  - unclear: Not clear how to curate in the bioregistry, follow up discussion required
  - irrelevant_other: Completely unrelated information
- `tests/test_curated_papers.py` module docstring: "Test for checking the integrity of the curated_papers TSV file."
- Test docstrings: class TestTSV "Tests for curated_papers tsv file."; setUp "Set up the test case."; validate_row "Validate a single row from the TSV file."; test_tsv_file "Tests all rows in TSV file are valid."
- `docs/source/curation.rst`: after the bulk_import automodapi line and a blank line, add title "Semi-automated Literature Curation", a 34-hyphen underline, then `.. automodapi:: bioregistry.curation.literature` directly below.

## Test requirements
- `TestTSV` subclasses unittest.TestCase with methods setUp, validate_row(row), test_tsv_file.
- Imports exactly: csv; unittest; datetime from datetime; CURATED_PAPERS_PATH and ORCID_PATTERN from bioregistry.constants; COLUMNS and CurationRelevance from bioregistry.curation.literature. Do not import `re`.
- setUp: `self.relevancy_types` holds the CurationRelevance member names.
- test_tsv_file: read CURATED_PAPERS_PATH with csv.DictReader (tab delimiter); enumerate rows from 1; wrap each in subTest with row number and data; call validate_row.
- validate_row checks:
  - COLUMNS names are row keys.
  - pmid: isdigit; message "PubMed identifier should be an integer".
  - pr_added, when non-empty: isdigit; message "Pull Request should be an integer".
  - relevant: "0" or "1".
  - relevancy_type: in self.relevancy_types.
  - orcid: assertRegex against ORCID_PATTERN.
  - notes, when present: no leading or trailing double quote; short rows must not fail.
  - date_curated: strptime with "%Y-%m-%d"; on ValueError, fail with "date_curated should follow format YYYY-MM-DD".
- Omit the commented-out prefix check; edit no existing tests.
