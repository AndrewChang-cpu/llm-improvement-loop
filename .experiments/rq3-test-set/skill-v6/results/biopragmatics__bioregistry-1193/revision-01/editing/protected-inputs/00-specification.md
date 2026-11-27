Curate literature into a TSV dataset and register the furna provider under the pdb resource.

## API contracts
- New module `bioregistry.curation.literature`; `__all__` lists exactly `CurationRelevance` and `COLUMNS`.
- `COLUMNS`: ordered list of seven strings: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes.
- `CurationRelevance`: enum with base classes str, then enum.Enum. Members in this order, values auto-generated: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other.
- The test compares relevancy_type against member names, so the TSV stores names such as new_provider, not values.
- constants: new `CURATED_PAPERS_PATH` equals the data directory joined with `curated_papers.tsv`; placed after CONTEXTS_PATH, same pattern.
- `ORCID_PATTERN` already exists in constants; reuse it, do not redefine.

## Data model
- `src/bioregistry/data/curated_papers.tsv`: tab-separated, UTF-8, no quoting.
- Header: the COLUMNS names in COLUMNS order, tab-separated.
- 20 data rows, in the order below. orcid is 0009-0009-5240-7463 on every row. pr_added is 1193 on the first two rows only, empty otherwise. Empty cells are empty strings.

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

- Provider: in `src/bioregistry/data/bioregistry.json`, pdb resource key `providers`, a list of one object:
  - code `furna`; name `furna`.
  - description: "FURNA (Functions of RNAs) is a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB)."
  - homepage `https://seq2fun.dcmb.med.umich.edu/furna/`.
  - uri_format `https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1`.
  - publications: one object; pubmed `"39074139"` (string); doi `10.1371/journal.pbio.3002476`; pmc `PMC11309384`; title "FURNA: A database for functional annotations of RNA structures"; year 2024 (integer).
- Keys sorted alphabetically in every object. In pdb, `providers` sits between `prefixcommons` and `publications`.

## Module architecture
- `src/bioregistry/curation/literature.py`: new; holds the names in API contracts.
- `src/bioregistry/constants.py`: add CURATED_PAPERS_PATH.
- `src/bioregistry/data/curated_papers.tsv`: new data file.
- `src/bioregistry/curation/curated_papers.csv`: delete.
- `src/bioregistry/data/bioregistry.json`: pdb `providers` entry.
- `docs/source/curation.rst`: new automodapi section.
- `tests/test_curated_papers.py`: new test module.

## Implementation constraints
- literature.py imports only enum; add no other import or dependency.
- Delete curated_papers.csv; do not append to it or keep a copy in the curation package.
- Place furna only under pdb `providers`: not in pdb `miriam`, not as a new top-level resource, no `provides` key.
- Publication key is `pubmed`; no `pubmed_id` key.
- Keep bioregistry.json sorted-key JSON, indent 2, ensure_ascii false; test_lint compares exact text.
- Change no existing entries or constants beyond the additions listed here.

## Documentation
- literature.py module docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- CurationRelevance docstring: "An enumeration for curation relevance."
- Each member gets a `#:` comment line above it:
  - new_prefix: A resource for new primary identifiers
  - new_provider: A resolver for existing identifiers
  - new_publication: A new publication for an existing prefix
  - not_identifiers_resource: A database, but not for identifier information
  - no_website: Paper suggestive of a new database, but no link to website provided
  - existing: An existing entry in the bioregistry
  - unclear: Not clear how to curate in the bioregistry, follow up discussion required
  - irrelevant_other: Completely unrelated information
- docs/source/curation.rst: after the bulk_import automodapi block, one blank line, then title "Semi-automated Literature Curation", underline of 34 hyphens, blank line, `.. automodapi:: bioregistry.curation.literature`.

## Test requirements
- New `tests/test_curated_papers.py`; class `TestTSV(unittest.TestCase)`; method `test_tsv_file`.
- setUp: set of CurationRelevance member names.
- test_tsv_file: read CURATED_PAPERS_PATH with csv DictReader, tab delimiter; check each row in a subTest labelled by row number and data.
- Per-row checks: every COLUMNS name is a key; pmid digits; pr_added digits when non-empty; relevant is "0" or "1"; relevancy_type is a member name; orcid matches ORCID_PATTERN; notes does not start or end with a double quote; date_curated parses as %Y-%m-%d.
- Do not edit or delete existing tests.
