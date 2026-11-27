# Curated literature TSV, literature module, and FURNA as a PDB provider

## Module architecture
- Create src/bioregistry/curation/literature.py with the public names in API contracts and no others.
- Create src/bioregistry/data/curated_papers.tsv with the rows in Data model.
- Delete src/bioregistry/curation/curated_papers.csv.
- Add CURATED_PAPERS_PATH to src/bioregistry/constants.py directly after CONTEXTS_PATH.
- Add the FURNA provider to the top-level pdb resource in src/bioregistry/data/bioregistry.json, as a providers key between prefixcommons and publications.
- Add the literature section to docs/source/curation.rst, as described in Documentation.
- Leave .github/workflows/paper_ranking.yml unchanged, including its link to the deleted CSV.

## API contracts
- CURATED_PAPERS_PATH: DATA_DIRECTORY joined with the file name curated_papers.tsv. Do not add it to constants.py __all__.
- literature.py __all__ lists CurationRelevance, then COLUMNS.
- COLUMNS: list of seven strings in this order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes.
- CurationRelevance: enumeration subclassing str and enum.Enum; member values are the enum module's automatic values.
- CurationRelevance members, in order: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other.
- relevancy_type values must equal member names. The test compares names, not values.

## Implementation constraints
- Keep curation records only in the TSV. Add no loader, parser, or writer.
- Register FURNA only in the pdb providers key. Add no top-level resource, prefix alias, provides entry, or MIRIAM entry.
- Change no other field of the pdb resource and no other resource.
- Keep bioregistry.json in the form the lint test produces: sorted keys, two-space indentation, non-ASCII unescaped.
- Format Python with black at line length 100 and isort with profile black.
- literature.py imports only the standard-library enum module.

## Data model
- curated_papers.tsv is UTF-8 and tab-delimited, and ends with one newline.
- Line 1 is the COLUMNS names joined by tabs.
- Every line has exactly seven tab-separated fields in COLUMNS order.
- An empty field is an empty string between two tabs. A line whose pr_added and notes are empty ends with two tab characters.
- Data lines, in file order:

| pmid | relevant | orcid | date_curated | relevancy_type | pr_added | notes |
|---|---|---|---|---|---|---|
| 39104285 | 1 | 0009-0009-5240-7463 | 2024-09-24 | new_provider | 1193 | Provider for UniProt IDs, issue with curation due to multiple URI formats depending on plant species |
| 39074139 | 1 | 0009-0009-5240-7463 | 2024-09-24 | new_provider | 1193 | Resolver for PDB IDs |
| 39014503 | 0 | 0009-0009-5240-7463 | 2024-09-25 | no_website | | |
| 39047988 | 0 | 0009-0009-5240-7463 | 2024-09-25 | irrelevant_other | | |
| 39115390 | 0 | 0009-0009-5240-7463 | 2024-09-26 | irrelevant_other | | |
| 39095357 | 0 | 0009-0009-5240-7463 | 2024-09-26 | irrelevant_other | | |
| 39084442 | 0 | 0009-0009-5240-7463 | 2024-09-27 | not_identifiers_resource | | |
| 38991851 | 1 | 0009-0009-5240-7463 | 2024-09-28 | unclear | | identifiers for sharing, retrieving, and validating sample metadata. Unclear if this should be curated as a prefix, provider or a separate registry |
| 38991828 | 0 | 0009-0009-5240-7463 | 2024-09-28 | irrelevant_other | | |
| 39049520 | 0 | 0009-0009-5240-7463 | 2024-09-30 | not_identifiers_resource | | |
| 39104826 | 1 | 0009-0009-5240-7463 | 2024-10-01 | existing | | Already present in the bioregistry as a provider for mesh prefix |
| 39050757 | 0 | 0009-0009-5240-7463 | 2024-10-01 | irrelevant_other | | |
| 39064021 | 0 | 0009-0009-5240-7463 | 2024-10-01 | irrelevant_other | | |
| 39028894 | 0 | 0009-0009-5240-7463 | 2024-10-04 | not_identifiers_resource | | |
| 39044201 | 0 | 0009-0009-5240-7463 | 2024-10-04 | not_identifiers_resource | | Potential resource for rare diseases identifiers, but not identifier information |
| 39088253 | 0 | 0009-0009-5240-7463 | 2024-10-05 | irrelevant_other | | |
| 39119155 | 0 | 0009-0009-5240-7463 | 2024-10-05 | irrelevant_other | | |
| 39005357 | 0 | 0009-0009-5240-7463 | 2024-10-05 | irrelevant_other | | |
| 39044130 | 0 | 0009-0009-5240-7463 | 2024-10-05 | irrelevant_other | | |
| 39010878 | 0 | 0009-0009-5240-7463 | 2024-10-05 | irrelevant_other | | |

- Only the first two data lines have pr_added 1193. Every other pr_added field is empty.
- FURNA provider: one object in the pdb providers list, with exactly these keys:
  - code: furna (lowercase)
  - name: furna (lowercase)
  - description: FURNA (Functions of RNAs) is a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank (PDB).
  - homepage: https://seq2fun.dcmb.med.umich.edu/furna/
  - uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1
  - publications: one object with doi 10.1371/journal.pbio.3002476, pmc PMC11309384, pubmed "39074139" as a string, title "FURNA: A database for functional annotations of RNA structures", and year 2024 as an integer.
- Sort keys alphabetically inside each object.

## Documentation
- literature.py module docstring: "Utilities for working with the data produced by the semi-automated curation workflow."
- CurationRelevance docstring: "An enumeration for curation relevance." Each member has a `#:` comment line directly above it with this text:
  - new_prefix: A resource for new primary identifiers
  - new_provider: A resolver for existing identifiers
  - new_publication: A new publication for an existing prefix
  - not_identifiers_resource: A database, but not for identifier information
  - no_website: Paper suggestive of a new database, but no link to website provided
  - existing: An existing entry in the bioregistry
  - unclear: Not clear how to curate in the bioregistry, follow up discussion required
  - irrelevant_other: Completely unrelated information
- The pr_added element of COLUMNS has the trailing comment: links back to the PR where curations were done.
- docs/source/curation.rst: after the Bulk Import entry, add a blank line, then the section title "Semi-automated Literature Curation".
- The title is 34 characters. Underline it with exactly 34 hyphens, the same length as the title.
- Then add an automodapi entry for bioregistry.curation.literature in the format of the Bulk Import entry.

## Test requirements
- Create tests/test_curated_papers.py with module docstring "Test for checking the integrity of the curated_papers TSV file." Define no __all__ in it.
- Class TestTSV (unittest.TestCase), docstring "Tests for curated_papers tsv file." Method test_tsv_file, docstring "Tests all rows in TSV file are valid."
- The valid relevancy_type set is the CurationRelevance member names.
- test_tsv_file opens CURATED_PAPERS_PATH and reads it with csv.DictReader using a tab delimiter. Check each row inside its own subtest.
- Per row, check in this order:
  - Each COLUMNS name is a key of the row (assertIn).
  - pmid: assertTrue on the isdigit result, with msg "PubMed identifier should be an integer".
  - pr_added: only when the value is non-empty, assertTrue on the isdigit result, with msg "Pull Request should be an integer".
  - relevant: assertIn among "0" and "1".
  - relevancy_type: assertIn among the member names.
  - orcid: assertRegex against ORCID_PATTERN. Do not use assertTrue or assertIsNotNone on a regex match.
  - notes: only when the value is not None. It must neither start nor end with a double quote (assertFalse).
  - date_curated: parse with the format "%Y-%m-%d". On ValueError, call self.fail with "date_curated should follow format YYYY-MM-DD".
- csv.DictReader yields None for fields that a short row lacks. The notes guard exists for that case.
- Do not check a prefix column; none exists.
- Do not edit or delete existing tests. tests/test_data.py test_lint must pass.
