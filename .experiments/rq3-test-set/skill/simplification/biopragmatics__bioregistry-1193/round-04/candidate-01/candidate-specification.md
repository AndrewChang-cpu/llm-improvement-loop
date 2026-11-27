# Curated literature TSV and FURNA PDB provider

## Module architecture
- Create literature.py (API contract names only) in src/bioregistry/curation and curated_papers.tsv in src/bioregistry/data. Delete src/bioregistry/curation/curated_papers.csv.
- Add CURATED_PAPERS_PATH to constants.py after CONTEXTS_PATH.

## API contracts
- CURATED_PAPERS_PATH: DATA_DIRECTORY joined with curated_papers.tsv; not in constants.py __all__.
- literature.py __all__: CurationRelevance, then COLUMNS; imports only enum.
- COLUMNS: ordered strings: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes.
- CurationRelevance: str and enum.Enum, automatic values, Documentation member order.

## Implementation constraints
- Add no loader, parser, or writer. Add FURNA to bioregistry.json pdb providers between prefixcommons and publications, adding no other resource, field, alias, provides, or MIRIAM entry.
- Keep bioregistry.json sorted, two-space indented, non-ASCII unescaped.
- Format Python with black (line length 100) and isort (profile black).

## Data model
- curated_papers.tsv: UTF-8, tab-delimited, one trailing newline. Line 1: COLUMNS names; other lines: fields in that order, empty when blank.
- Every row's orcid is 0009-0009-5240-7463, not shown in the table.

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

- FURNA provider object with exactly these keys:
  - code and name: furna
  - description: FURNA (Functions of RNAs): ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB).
  - homepage: https://seq2fun.dcmb.med.umich.edu/furna/
  - uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1
  - publications: object with doi 10.1371/journal.pbio.3002476, pmc PMC11309384, pubmed "39074139" as a string, title "FURNA: A database for functional annotations of RNA structures", and year 2024 as an integer.

## Documentation
- CurationRelevance docstring: "An enumeration for curation relevance."; each member gets a `#:` comment:
  - new_prefix: Resource for new primary identifiers
  - new_provider: Resolver for existing identifiers
  - new_publication: New publication for an existing prefix
  - not_identifiers_resource: Database, but not for identifier information
  - no_website: Paper suggesting a new database, no website link
  - existing: Existing entry in the bioregistry
  - unclear: Curation unclear, follow-up discussion required
  - irrelevant_other: Completely unrelated information
- literature.py docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- docs/source/curation.rst: after Bulk Import, add a blank line, a 34-hyphen-underlined "Semi-automated Literature Curation" title, and an automodapi entry for bioregistry.curation.literature.

## Test requirements
- tests/test_curated_papers.py: module docstring "Test for checking the integrity of the curated_papers TSV file."; no __all__.
- TestTSV (unittest.TestCase), docstring "Tests for curated_papers tsv file."; test_tsv_file, docstring "Tests all rows in TSV file are valid.". It reads CURATED_PAPERS_PATH via tab-delimited csv.DictReader; checks each row in a subtest:
  - pmid and non-empty pr_added must be digits, with messages "PubMed identifier should be an integer" and "Pull Request should be an integer".
  - relevant is "0" or "1"; relevancy_type is a member name; orcid matches ORCID_PATTERN.
  - notes, when not None: no leading or trailing double quote.
  - date_curated parses as "%Y-%m-%d"; on ValueError, fail with "date_curated should follow format YYYY-MM-DD".
- test_lint must pass; existing tests stay unchanged.
