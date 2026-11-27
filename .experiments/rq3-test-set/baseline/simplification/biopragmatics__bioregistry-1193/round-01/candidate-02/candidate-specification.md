## Goals
1. Record a semi-automated literature curation pass as a typed, validated, tab-separated dataset in the data directory, with a public schema (ordered columns and relevancy vocabulary) that the validation test imports.
2. Register the FURNA RNA-structure resolver as a provider of the existing PDB prefix through the providers extension point. FURNA is not a new prefix.

## Scope
In scope: a curation schema module; a path constant for the curated-papers TSV; the TSV; removal of curated_papers.csv; a providers list on the pdb record containing FURNA; a documentation entry; a validation test.
Out of scope: changes to existing resources or existing pdb keys (mappings, publications); changes to externally sourced sections (for example MIRIAM-owned data); changes to the MIRIAM importer; a new FURNA prefix.

## Assumptions
- The constants module already defines the data directory constant and the ORCID regular-expression constant. Reuse both.
- No repository code reads curated_papers.csv. The validation test is the only consumer of the new TSV.
- The test runs from the repository root with the package installed.
- The curator ORCID and notes come from the task's source metadata (files.json). Copy them verbatim; do not derive them from the pull request body or invent them.

## Terminology
- Curated row: one TSV line describing one candidate paper (one PubMed identifier).
- relevancy_type vocabulary: exactly the eight member names of the CurationRelevance enumeration: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other. Matching is by member name; any other value is invalid.
- Provider: an entry in a resource's providers list, resolving identifiers that already belong to that resource's prefix.
- Prefix (top-level resource): an identifier namespace with its own record. A PDB resolver is not a prefix.

## Workflows
Curation pass:
1. Each candidate paper in the issue gets exactly one curated row: 20 rows in the order below, with no omissions or extras.
2. Each row records relevant (0 or 1), relevancy_type, curator ORCID, curation date, pull request number, and notes. Pull request number 1193 appears only on the two new_provider rows (PMIDs 39104285 and 39074139); the other 18 leave it empty.
3. Required rows (PMID | relevant | relevancy_type | date_curated):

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

4. Five rows carry a curator note, copied exactly; all other notes are empty:
- 39104285: Provider for UniProt IDs, issue with curation due to multiple URI formats depending on plant species
- 39074139: Resolver for PDB IDs
- 38991851: identifiers for sharing, retrieving, and validating sample metadata. Unclear if this should be curated as a prefix, provider or a separate registry
- 39104826: Already present in the bioregistry as a provider for mesh prefix
- 39044201: Potential resource for rare diseases identifiers, but not identifier information

FURNA provider registration:
1. Add one providers list to the top-level pdb record in the bioregistry data file. The pdb record has no providers list before this change. The list contains exactly one entry, for FURNA. Other pdb keys stay unchanged.
2. Its publication is PMID 39074139 (see Data model). Its curated row records new_provider and relevant 1.

## Data model
Curated-papers data file:
- Location: the data directory, named curated_papers.tsv, replacing curation/curated_papers.csv.
- UTF-8, tab-delimited, one header line then one line per row. Every row has exactly seven fields; an empty field is an empty tab-separated field. Header names are lowercase with no surrounding spaces.
- Header columns, in order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes.
- pmid: all digits (a PubMed identifier).
- relevant: integer 0 or 1.
- orcid: 0009-0009-5240-7463 on all 20 rows, taken from the source metadata. Placeholders, such as all zeros, are forbidden even if they match the pattern.
- date_curated: YYYY-MM-DD.
- relevancy_type: a CurationRelevance member name.
- pr_added: 1193 on the two new_provider rows only; empty on the other 18.
- notes: free text as listed in Workflows item 4; empty otherwise. A non-empty note must not begin or end with a double-quote character.

FURNA provider record: a providers list placed as a sibling of the existing publications list on the pdb record. Not nested in any sub-object and not in the MIRIAM-sourced section.
- code and name: furna
- description: one sentence that expands FURNA as "Functions of RNAs", describes it as a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank, and includes the "(PDB)" qualifier.
- homepage: https://seq2fun.dcmb.med.umich.edu/furna/ (the resource's own site, not a publication page).
- uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1, where $1 is the PDB identifier.
- publications: exactly one object. title is the string "FURNA: A database for functional annotations of RNA structures". year is the integer 2024. pubmed is the string "39074139", written quoted, never bare, because the Publication schema declares it an optional string. pmc is the string PMC11309384. doi is the string 10.1371/journal.pbio.3002476. Use only the declared keys: title, year, pubmed, pmc, doi.
- Object keys follow the repository's sorted-key JSON convention.

## API contracts
- Constants module: one public path constant, CURATED_PAPERS_PATH, the path to the TSV inside the existing data directory constant. Define it beside the other data-file path constants. Do not add it to the module's public-name list.
- Literature module: expose exactly these public names, listed in its public-name declaration: COLUMNS (the ordered list of the seven column names) and CurationRelevance (an enumeration with a str base whose eight members are named as in Terminology).
- Member values are assigned automatically and are not part of the contract. Lookup and comparison use member names, because the TSV stores names.
- Each member has a one-line attribute doc-comment above it: a comment line beginning with a hash followed by a colon, describing its meaning (for example, new_provider is a resolver for existing identifiers). This makes generated API documentation show each meaning.
- No other public names are required.

## Module architecture
- Create a module named literature in the curation package, with a one-line module docstring. It contains only the column list and the enumeration.
- Import the standard-library enum module as a module and derive the enumeration from its Enum base, matching existing repository usage. Do not import the Enum name directly.
- The module has no reading, writing, or validation logic; validation lives in the test. It depends only on the standard library.
- The path constant lives in the constants module, which must not import from the curation package.
- Delete curation/curated_papers.csv and keep no copy. Put the TSV in the data directory, not the curation package.

## Implementation constraints
- Register FURNA only through the pdb record's providers list. Do not create a top-level FURNA prefix, and do not place FURNA in MIRIAM-sourced or other externally generated sections, which importers rebuild.
- Keep the existing JSON formatting, indentation, and sorted-key order so the sorted-JSON lint check passes.
- Do not modify any existing resource beyond adding FURNA and its curation data.
- Type the FURNA publication fields as specified in Data model. Write no publication identifier as a bare number.

## Dependencies
- No new third-party packages. The only standard-library dependency is the enumeration module. Reuse the existing ORCID pattern constant; do not copy the pattern into the new module or the test.

## Naming
- Provider code and name: lowercase furna, not FURNA.
- Enumeration member names, relevancy_type values, and column names: lowercase snake_case.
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
The header matches the seven column names exactly, in order.

## Error handling
- The bioregistry data must continue to load at package import. A provider or publication that fails schema validation under pydantic 1 or pydantic 2 is a defect, even if row-level TSV validation passes.

## Logging
- No logging is required.

## Documentation
- Add a section titled "Semi-automated Literature Curation" to the curation documentation source, after the Bulk Import section, in the same heading style.
- The underline must be exactly 34 characters, the title length; a shorter underline breaks the documentation build.
- Use the automodapi directive with no options for the literature module, as the Bulk Import entry does. Do not use automodule.

## Performance
- No requirement beyond existing data-loading behavior.

## Security
- No requirement; the feature adds static data and a schema only.

## Reliability
- The FURNA publication must validate against the existing publication schema under pydantic 1 and pydantic 2, so importing the package succeeds under either. A bare numeric pubmed value breaks pydantic 2 and is not acceptable.

## Usability
- No requirement beyond the documentation entry.

## Compatibility
- No repository code reads the legacy CSV, so removing it affects nothing else.
- Existing pdb keys and all other resources are unchanged, so existing identifier resolution is unchanged.

## Operations
- No requirement.

## Maintainability
- Every line of the new schema module and test module must be at most 100 characters, the repository's black line length. Wrap long expressions and assertion messages instead of extending lines.
- The new Python files must pass the repository's flake8-black lint without reformatting.

## Behavioral acceptance criteria
- The TSV validation test passes.
- The data file has exactly the 20 rows in the Workflows table, under the Data model header.
- Every row carries orcid 0009-0009-5240-7463; no placeholder appears.
- The five curator notes appear verbatim on their rows; all other notes are empty.
- pr_added is 1193 on exactly the two new_provider rows and empty elsewhere.
- The pdb record gains a providers list with exactly one entry, furna. Other pdb keys are unchanged, and no top-level furna prefix exists.
- The furna publication has string pubmed "39074139" and integer year 2024, with no bare numeric identifier.
- Resolving a PDB identifier through furna substitutes it into uri_format, yielding the FURNA pdb.cgi URL.
- The literature module and path constant import without error, and the bioregistry package imports under pydantic 1 and pydantic 2.
- No line in the new Python files exceeds 100 characters.

## Test requirements
- Add tests/test_curated_papers.py with one test case class, TestTSV, and one test method, test_tsv_file.
- The test reads the TSV at the path constant with a tab delimiter and checks every row against the Validation rules, each row as a subtest.
- The test imports COLUMNS and CurationRelevance from the literature module, the path constant, and the ORCID pattern from the constants module.
- A commented-out prefix check is not required.
