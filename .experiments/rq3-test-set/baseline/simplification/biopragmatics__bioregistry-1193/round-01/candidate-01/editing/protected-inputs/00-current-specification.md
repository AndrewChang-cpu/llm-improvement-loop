## Goals
1. Record the outcome of a semi-automated literature curation pass (candidate papers from the bioregistry curation issue) as a typed, validated, tab-separated dataset stored in the data directory, with a public schema (ordered column list and relevancy vocabulary) that the validation test imports.
2. Register the FURNA RNA-structure resolver as a provider of the existing PDB prefix, using the existing providers extension point. It is not a new prefix.

## Scope
In scope: a new curation schema module; a new path constant for the curated-papers TSV; the TSV itself; removal of the legacy curated_papers.csv; a new providers list on the top-level pdb record containing the FURNA entry; a documentation entry; a validation test.
Out of scope: changes to any existing resource; changes to any existing key of the pdb record (mappings, publications); changes to externally sourced sections (for example MIRIAM-owned data); changes to the MIRIAM importer; creating a new prefix for FURNA.

## Assumptions
- The repository already defines a data directory constant and an ORCID regular-expression constant in the constants module; both are reused, not redefined.
- Nothing in the repository reads the legacy curated_papers.csv; the validation test is the only consumer of the new TSV.
- The validation test is run from the repository root with the package installed.
- The task's source metadata file list (files.json) contains the curator ORCID and the curator notes listed in Workflows. These values are copied from that source. They are not derived from the pull request body, and they are not invented.

## Terminology
- Curated row: one line of the curated-papers TSV describing one candidate paper (one PubMed identifier).
- relevancy_type vocabulary: exactly the eight member names of the CurationRelevance enumeration: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other. The vocabulary is matched by member name; a value outside this set is invalid.
- Provider: an entry in a resource's providers list. It is a resolver for identifiers that already belong to that resource's prefix.
- Prefix (top-level resource): an identifier namespace with its own record. A resolver for PDB identifiers is not a prefix.

## Workflows
Curation pass:
1. Each candidate paper identified in the issue gets exactly one curated row. The data file has 20 rows in total; no candidate is omitted and no extra row is added. Rows appear in the order of the table below.
2. Each row records relevant (0 or 1), relevancy_type (a vocabulary member), the curator ORCID, the curation date, the pull request number, and notes. The pull request number 1193 is recorded only on the two rows whose relevancy_type is new_provider (PMIDs 39104285 and 39074139). Every other row leaves the pull request number empty.
3. The required rows are below (PMID | relevant | relevancy_type | date_curated). The two entries with a provider or resolver meaning are PMIDs 39104285 and 39074139.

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

4. Five rows carry a curator note. Each note is the exact text listed here. Every other row has an empty notes field.
- 39104285: Provider for UniProt IDs, issue with curation due to multiple URI formats depending on plant species
- 39074139: Resolver for PDB IDs
- 38991851: identifiers for sharing, retrieving, and validating sample metadata. Unclear if this should be curated as a prefix, provider or a separate registry
- 39104826: Already present in the bioregistry as a provider for mesh prefix
- 39044201: Potential resource for rare diseases identifiers, but not identifier information

FURNA provider registration:
1. Add one providers list to the top-level pdb record in the bioregistry data file. The pdb record has no providers list before this change. The new list contains exactly one entry, for FURNA. The other keys of the pdb record stay unchanged.
2. Its publication is PMID 39074139 (see Data model). The curated row for that PMID records relevancy_type new_provider and relevant 1.

## Data model
Curated-papers data file:
- Location: the data directory, named curated_papers.tsv. It replaces the legacy curation/curated_papers.csv.
- Encoding and format: UTF-8, tab-delimited, one header line followed by one line per row, no trailing whitespace padding in header names. An empty field is written as an empty tab-separated field, so every row has exactly seven fields.
- Header: the seven columns, in this order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes. Header names are lowercase with no surrounding spaces.
- pmid: all digits (a PubMed identifier).
- relevant: the integer 0 or 1.
- orcid: the curator ORCID 0009-0009-5240-7463, recorded identically on all 20 rows. The value is taken from the task's source metadata (see Assumptions). It must match the repository ORCID pattern. Placeholder or invented values, such as all zeros, are not permitted even when they match the pattern.
- date_curated: calendar date in YYYY-MM-DD form.
- relevancy_type: a CurationRelevance member name (see Validation).
- pr_added: the integer 1193 on the two new_provider rows (PMIDs 39104285 and 39074139) only. The other 18 rows leave this field empty.
- notes: free text. The five notes are listed in Workflows item 4; all other rows are empty. A non-empty note must not begin or end with a double-quote character.

FURNA provider record (a providers list placed as a sibling of the existing publications list on the top-level pdb record; not nested in any sub-object and not in the MIRIAM-sourced section):
- code: furna
- name: furna
- description: one sentence that expands FURNA as "Functions of RNAs", describes it as a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank, and includes the "(PDB)" qualifier.
- homepage: https://seq2fun.dcmb.med.umich.edu/furna/ (the resource's own site, not a publication page)
- uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1 , where $1 is the PDB identifier
- publications: exactly one publication object. Field types are fixed: title is a string ("FURNA: A database for functional annotations of RNA structures"); year is an integer (2024); pubmed is a string ("39074139"), written in the data file as a quoted value, never as a bare number, because the repository's Publication schema declares pubmed as an optional string; pmc is a string (PMC11309384); doi is a string (10.1371/journal.pbio.3002476). Use only the declared publication keys (title, year, pubmed, pmc, doi).
- Object keys follow the repository's sorted-key JSON convention.

## API contracts
- Constants module: expose one public path constant named CURATED_PAPERS_PATH, the path to the curated-papers TSV inside the existing data directory constant. Define it next to the other data-file path constants. The reference does not add it to the module's existing public-name list.
- Literature module (see Module architecture): expose exactly these public names and list them in the module's public-name declaration: COLUMNS (the ordered list of the seven column names above) and CurationRelevance (an enumeration type with a str base whose eight members are named as in Terminology).
- Member values of CurationRelevance are assigned automatically by the enumeration mechanism. They are not part of the contract. Lookup and comparison are by member name, and the TSV stores member names.
- Each enumeration member carries a one-line attribute doc-comment (a comment line beginning with a hash followed by a colon) placed on the line above the member, describing its meaning. Examples: new_provider is a resolver for existing identifiers; unclear needs follow-up discussion. The doc-comment form is what makes the generated API documentation show each member's meaning.
- No other public names are required.

## Module architecture
- Create a new module named literature in the curation package. Give it a one-line module docstring. It contains only the column list and the enumeration type.
- Import the standard-library enum module as a module and derive the enumeration from its Enum base, matching the repository's existing enum usage. Do not import the Enum name directly.
- The module has no reading, writing, or validation logic; the validation lives in the test. It depends only on the standard library.
- The path constant lives in the constants module, not in the curation package. The constants module must not import from the curation package.
- Delete the legacy curation/curated_papers.csv. Do not keep a copy.
- Put the TSV in the data directory, not in the curation package.

## Implementation constraints
- Register FURNA only through the providers extension point of the top-level pdb record. Do not create a top-level prefix for FURNA. Do not place it in MIRIAM-sourced or other externally generated sections, which importers rebuild.
- Keep the existing JSON formatting, indentation, and sorted-key order of the data file so that the sorted-JSON lint check passes.
- Do not modify any existing resource other than adding the FURNA provider and its curation data.
- Type the FURNA publication fields as specified in Data model (pubmed as a string, year as an integer). Do not write any publication identifier as a bare number.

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

## Error handling
- The bioregistry data must continue to load at package import. A provider or publication entry that fails schema validation under either pydantic 1 or pydantic 2 is a defect, even if the row-level TSV validation passes.

## Logging
- No logging is required by this feature.

## Documentation
- Add a section to the curation documentation source titled "Semi-automated Literature Curation", placed after the Bulk Import section, using the same heading style as the Bulk Import section.
- The heading underline must be exactly as long as the title (34 characters). A shorter underline breaks the documentation build.
- The section entry uses the automodapi directive, with no options, for the literature module, as the Bulk Import entry does. Do not use the automodule directive.

## Performance
- No performance requirement applies beyond the existing data-loading behavior.

## Security
- No security requirement applies; the feature adds static data and a schema only.

## Reliability
- The FURNA provider's publication must validate against the repository's existing publication schema under both pydantic 1 and pydantic 2, so that importing the bioregistry package succeeds under either version. A bare numeric pubmed value breaks import under pydantic 2 and is not acceptable.

## Usability
- No usability requirement applies beyond the documentation entry.

## Compatibility
- Removing the legacy CSV changes a data file that no repository code reads; other tooling is unaffected.
- Existing keys of the pdb record (mappings, publications) and all other resources are unchanged, so existing identifier resolution is unchanged.

## Operations
- No operational requirement applies.

## Maintainability
- Every line of the new schema module and the new test module must be at most 100 characters, the line length set for black in the repository configuration. Wrap long assertion messages and long expressions instead of extending lines.
- The new Python files must pass the repository's black-based lint (flake8-black) without reformatting.

## Behavioral acceptance criteria
- The validation test for the curated-papers TSV passes.
- The data file has exactly 20 rows matching the Workflows table (PMID, relevant, relevancy_type, date) and the header in Data model.
- Every row carries the same orcid value, 0009-0009-5240-7463, and no placeholder value appears.
- The five curator notes in Workflows item 4 appear verbatim on their rows, and all other notes are empty.
- pr_added is 1193 on exactly the two new_provider rows and empty on the other 18 rows.
- The top-level pdb record gains a providers list containing exactly one entry, furna; the other keys of the pdb record are unchanged; no top-level furna prefix exists.
- The furna provider's publication has a string pubmed value "39074139" and an integer year 2024; no publication object in the new provider contains a bare numeric identifier.
- Resolving a PDB identifier through the furna provider substitutes the identifier into the uri_format, yielding the FURNA pdb.cgi URL.
- The curated-papers module and the path constant import without error, and the bioregistry package imports without error under pydantic 1 and pydantic 2.
- No line in the new Python files exceeds 100 characters.

## Test requirements
- Add tests/test_curated_papers.py containing one test case class (TestTSV) with one test method (test_tsv_file).
- The test reads the TSV at the path constant with a tab delimiter, and validates every row against the Validation rules using each row as a subtest.
- The test imports COLUMNS and CurationRelevance from the literature module, the path constant, and the ORCID pattern from the constants module.
- A commented-out prefix check is not required.
