# Curated literature TSV and FURNA PDB provider

## Module architecture
- Create src/bioregistry/curation/literature.py and src/bioregistry/data/curated_papers.tsv.
- Delete src/bioregistry/curation/curated_papers.csv.
- Add CURATED_PAPERS_PATH to src/bioregistry/constants.py after CONTEXTS_PATH.
- Add FURNA to the pdb providers in src/bioregistry/data/bioregistry.json, between prefixcommons and publications.
- Leave .github/workflows/paper_ranking.yml unchanged.

## API contracts
- CURATED_PAPERS_PATH: DATA_DIRECTORY joined with curated_papers.tsv. Do not add it to constants.py __all__.
- literature.py __all__ lists CurationRelevance, then COLUMNS.
- COLUMNS: seven strings in order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes.
- CurationRelevance: str and enum.Enum with automatic values. Members in order: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other.

## Implementation constraints
- Add no loader, parser, or writer for curation records; keep them only in the TSV.
- Register FURNA only under pdb providers. Add no other resource, field, prefix alias, provides entry, or MIRIAM entry.
- Keep bioregistry.json lint-clean: sorted keys, two-space indentation, unescaped non-ASCII.
- Format Python with black (line length 100) and isort (profile black).
- literature.py imports only the standard-library enum module.

## Data model
- curated_papers.tsv: UTF-8, tab-delimited, one trailing newline. Line 1 holds the COLUMNS names.
- Every line has exactly seven COLUMNS-ordered fields, using empty strings for empty fields.
- Every row has orcid 0009-0009-5240-7463, which the table omits.

| pmid | relevant | date_curated | relevancy_type | pr_added | notes |
|---|---|---|---|---|---|
| 39104285 | 1 | 2024-09-24 | new_provider | 1193 | Provider for UniProt IDs; curation issue from multiple URI formats by plant species |
| 39074139 | 1 | 2024-09-24 | new_provider | 1193 | Resolver for PDB IDs |
| 39014503 | 0 | 2024-09-25 | no_website | | |
| 39047988 | 0 | 2024-09-25 | irrelevant_other | | |
| 39115390 | 0 | 2024-09-26 | irrelevant_other | | |
| 39095357 | 0 | 2024-09-26 | irrelevant_other | | |
| 39084442 | 0 | 2024-09-27 | not_identifiers_resource | | |
| 38991851 | 1 | 2024-09-28 | unclear | | identifiers for sharing, retrieving, and validating sample metadata. Unclear whether to curate as prefix, provider, or separate registry |
| 38991828 | 0 | 2024-09-28 | irrelevant_other | | |
| 39049520 | 0 | 2024-09-30 | not_identifiers_resource | | |
| 39104826 | 1 | 2024-10-01 | existing | | Already present as a provider for mesh prefix |
| 39050757 | 0 | 2024-10-01 | irrelevant_other | | |
| 39064021 | 0 | 2024-10-01 | irrelevant_other | | |
| 39028894 | 0 | 2024-10-04 | not_identifiers_resource | | |
| 39044201 | 0 | 2024-10-04 | not_identifiers_resource | | Potential rare diseases identifiers resource |
| 39088253 | 0 | 2024-10-05 | irrelevant_other | | |
| 39119155 | 0 | 2024-10-05 | irrelevant_other | | |
| 39005357 | 0 | 2024-10-05 | irrelevant_other | | |
| 39044130 | 0 | 2024-10-05 | irrelevant_other | | |
| 39010878 | 0 | 2024-10-05 | irrelevant_other | | |

- FURNA provider object, with exactly these keys:
  - code and name: furna
  - description: FURNA (Functions of RNAs) is a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB).
  - homepage: https://seq2fun.dcmb.med.umich.edu/furna/
  - uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1
  - publications: doi 10.1371/journal.pbio.3002476, pmc PMC11309384, pubmed "39074139" as a string, title "FURNA: A database for functional annotations of RNA structures", and year 2024 as an integer.

## Documentation
- literature.py module docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- CurationRelevance docstring: "An enumeration for curation relevance." Add a `#:` comment above each member:
  - new_prefix: A resource for new primary identifiers
  - new_provider: A resolver for existing identifiers
  - new_publication: A new publication for an existing prefix
  - not_identifiers_resource: A database, but not for identifier information
  - no_website: Paper suggestive of a new database, but no website link
  - existing: An existing entry in the bioregistry
  - unclear: Unclear how to curate; follow-up discussion required
  - irrelevant_other: Completely unrelated information
- pr_added in COLUMNS gets a trailing comment linking to the curation PR.
- docs/source/curation.rst: after the Bulk Import entry, add a blank line and the title "Semi-automated Literature Curation" underlined with 34 hyphens, and an automodapi entry for bioregistry.curation.literature in the Bulk Import format.

## Test requirements
- Create tests/test_curated_papers.py: module docstring "Test for checking the integrity of the curated_papers TSV file.", no __all__.
- Class TestTSV (unittest.TestCase), docstring "Tests for curated_papers tsv file." Method test_tsv_file, docstring "Tests all rows in TSV file are valid."
- test_tsv_file reads CURATED_PAPERS_PATH with csv.DictReader (tab delimiter), asserting per row in a subtest:
  - Each COLUMNS name is a row key.
  - pmid, and pr_added when non-empty, are digits (messages "PubMed identifier should be an integer" and "Pull Request should be an integer").
  - relevant is "0" or "1"; relevancy_type is a member name; orcid matches ORCID_PATTERN.
  - notes, when not None, has no leading or trailing double quote.
  - date_curated parses with "%Y-%m-%d"; on ValueError, self.fail with "date_curated should follow format YYYY-MM-DD".
- Do not edit or delete existing tests. tests/test_data.py test_lint must pass.
