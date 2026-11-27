## Goals
1. Record the outcome of a semi-automated literature curation pass (candidate papers from the bioregistry curation issue) as a typed, validated, tab-separated dataset stored in the data directory, with a public schema (ordered column list and relevancy vocabulary) that the validation test imports.
2. Register the FURNA RNA-structure resolver as a provider of the existing PDB prefix, using the existing providers extension point. It is not a new prefix.

## Scope
In scope: a new curation schema module; a new path constant for the curated-papers TSV; the TSV itself; removal of the legacy curated_papers.csv; the FURNA provider entry under the top-level pdb resource; a documentation entry; a validation test.
Out of scope: changes to the existing pdb providers (ebi, rcsb, pdbj); changes to any other resource; changes to externally sourced sections (for example MIRIAM-owned data); changes to the MIRIAM importer; creating a new prefix for FURNA.

## Assumptions
- The repository already defines a data directory constant and an ORCID regular-expression constant in the constants module; both are reused, not redefined.
- Nothing in the repository reads the legacy curated_papers.csv; the validation test is the only consumer of the new TSV.
- The validation test is run from the repository root with the package installed.

## Terminology
- Curated row: one line of the curated-papers TSV describing one candidate paper (one PubMed identifier).
- relevancy_type vocabulary: exactly the eight member names of the CurationRelevance enumeration: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other. The vocabulary is matched by member name; a value outside this set is invalid.
- Provider: an entry in a resource's providers list. It is a resolver for identifiers that already belong to that resource's prefix.
- Prefix (top-level resource): an identifier namespace with its own record. A resolver for PDB identifiers is not a prefix.

## Workflows
Curation pass:
1. Each candidate paper identified in the issue gets exactly one curated row. The data file has 20 rows in total; no candidate is omitted and no extra row is added.
2. Each row records relevant (0 or 1), relevancy_type (a vocabulary member), the curator ORCID, the curation date, the pull request number (1193 for this change), and optional notes.
3. The required rows are below (PMID | relevant | relevancy_type | date_curated). Notes are optional curator text; the two entries with a provider or resolver meaning are PMIDs 39104285 and 39074139.

39104285 | 1 | new_provider | 2024-09-24
39074139 | 1 | new_provider | 2024-09-24
39014503 | 0 | no_website | 2024-09-25
39047988 | 0 | irrelevant_other | 2024-09-25
39115390 | 0 | irrelevant_other | 2024-09-26
39095357 | 0 | irrelevant_other | 2024-09-26
39084442 | 0 | not_identifiers_resource | 2024-09-27
38991851 | 1 | unclear | 2024-09-28
38991828 | 0 | irrelevant_other | 2024-09-28
39049520 | 0 | not_identifiers_resource | 2024-09-30
39104826 | 1 | existing | 2024-10-01
39050757 | 0 | irrelevant_other | 2024-10-01
39064021 | 0 | irrelevant_other | 2024-10-01
39028894 | 0 | not_identifiers_resource | 2024-10-04
39044201 | 0 | not_identifiers_resource | 2024-10-04
39088253 | 0 | irrelevant_other | 2024-10-05
39119155 | 0 | irrelevant_other | 2024-10-05
39005357 | 0 | irrelevant_other | 2024-10-05
39044130 | 0 | irrelevant_other | 2024-10-05
39010878 | 0 | irrelevant_other | 2024-10-05

FURNA provider registration:
1. Add one provider entry for FURNA to the providers list of the top-level pdb resource in the bioregistry data file. The existing pdb providers stay as they are.
2. Its publication is PMID 39074139 (see Data model). The curated row for that PMID records relevancy_type new_provider and relevant 1.

## Data model
Curated-papers data file:
- Location: the data directory, named curated_papers.tsv. It replaces the legacy curation/curated_papers.csv.
- Encoding and format: UTF-8, tab-delimited, one header line followed by one line per row, no trailing whitespace padding in header names.
- Header: the seven columns, in this order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes. Header names are lowercase with no surrounding spaces.
- pmid: all digits (a PubMed identifier).
- relevant: the integer 0 or 1.
- orcid: the curator ORCID; must match the repository ORCID pattern. The reference uses the same curator value on every row.
- date_curated: calendar date in YYYY-MM-DD form.
- relevancy_type: a CurationRelevance member name (see Validation).
- pr_added: the integer 1193 for every row of this change; may be empty in general.
- notes: free text, may be empty; must not begin or end with a double-quote character.

FURNA provider record (inside the providers list of the top-level pdb resource):
- code: furna
- name: furna
- description: a one-sentence description of FURNA as a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank.
- homepage: https://seq2fun.dcmb.med.umich.edu/furna/ (the resource's own site, not a publication page)
- uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1 , where $1 is the PDB identifier
- publications: one publication object with title "FURNA: A database for functional annotations of RNA structures", year 2024, pubmed 39074139, pmc PMC11309384, doi 10.1371/journal.pbio.3002476. Use only the declared publication keys (title, year, pubmed, pmc, doi).
- Object keys follow the repository's sorted-key JSON convention.

## API contracts
- Constants module: expose one public path constant named CURATED_PAPERS_PATH, the path to the curated-papers TSV inside the existing data directory constant. Define it next to the other data-file path constants. The reference does not add it to the module's existing public-name list.
- Literature module (see Module architecture): expose exactly these public names and list them in the module's public-name declaration: COLUMNS (the ordered list of the seven column names above) and CurationRelevance (a string-valued enumeration type whose eight members are named as in Terminology, with values equal to the member names).
- Each enumeration member carries a one-line docstring-style comment describing its meaning (for example, new_provider is a resolver for existing identifiers; unclear needs follow-up discussion).
- No other public names are required.

## Module architecture
- Create a new module named literature in the curation package. Give it a one-line module docstring. It contains only the column list and the enumeration type.
- The module has no reading, writing, or validation logic; the validation lives in the test. It depends only on the standard library.
- The path constant lives in the constants module, not in the curation package. The constants module must not import from the curation package.
- Delete the legacy curation/curated_papers.csv. Do not keep a copy.
- Put the TSV in the data directory, not in the curation package.

## Implementation constraints
- Register FURNA only through the providers extension point of the top-level pdb resource. Do not create a top-level prefix for FURNA. Do not place it in MIRIAM-sourced or other externally generated sections, which importers rebuild.
- Keep the existing JSON formatting, indentation, and sorted-key order of the data file so that the sorted-JSON lint check passes.
- Do not modify any existing resource other than adding the FURNA provider and its curation data.

## Dependencies
- No new third-party packages. The only standard-library dependency is the enumeration module. Reuse the existing ORCID pattern constant; do not copy the pattern into the new module or the test.

## Naming
- Provider code and name: lowercase furna (not uppercase FURNA).
- Enumeration member names and relevancy_type values: lowercase snake_case, matching the vocabulary in Terminology.
- Column names: lowercase snake_case.
- File name: curated_papers.tsv.

## Validation
Each curated row must satisfy all of the following:
- pmid is non-empty and all digits.
- relevant is exactly "0" or "1".
- relevancy_type is exactly one CurationRelevance member name. Blank or undefined values are invalid.
- orcid matches the repository ORCID pattern.
- date_curated parses as YYYY-MM-DD.
- pr_added is empty or all digits.
- notes, if non-empty, does not begin or end with a double-quote character. Do not wrap notes in quotes.
- The header matches the seven column names exactly, in order.

## Documentation
- Add a section to the curation documentation source titled "Semi-automated Literature Curation", using the same heading style as the existing "Bulk Import" section, with an automodule-style entry for the literature module.

## Compatibility
- Removing the legacy CSV changes a data file that no repository code reads; other tooling is unaffected.
- Existing pdb providers (ebi, rcsb, pdbj) and all other resources are unchanged, so existing identifier resolution is unchanged.

## Behavioral acceptance criteria
- The validation test for the curated-papers TSV passes.
- The data file has exactly 20 rows matching the Workflows table (PMID, relevant, relevancy_type, date) and the header in Data model.
- The top-level pdb resource's providers list contains the three existing providers plus furna; no top-level furna prefix exists.
- Resolving a PDB identifier through the furna provider substitutes the identifier into the uri_format, yielding the FURNA pdb.cgi URL.
- The curated-papers module and the path constant import without error.

## Test requirements
- Add tests/test_curated_papers.py containing one test case class (TestTSV) with one test method (test_tsv_file).
- The test reads the TSV at the path constant with a tab delimiter, and validates every row against the Validation rules using each row as a subtest.
- The test imports COLUMNS and CurationRelevance from the literature module, the path constant, and the ORCID pattern from the constants module.
- A commented-out prefix check is not required.
