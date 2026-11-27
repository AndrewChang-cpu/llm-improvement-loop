## Goals
1. Record the outcome of a semi-automated literature curation pass (candidate papers from the bioregistry curation issue) as a typed, validated, tab-separated dataset in the data directory. A public schema (ordered column list and relevancy vocabulary) is imported by the validation test.
2. Register the FURNA RNA-structure resolver as a provider of the existing PDB prefix through the existing providers extension point. FURNA is not a new prefix.

## Scope
In scope: a new curation schema module; a new path constant; the curated-papers TSV; removal of the legacy curated_papers.csv; a new providers list on the top-level pdb record containing the FURNA entry; a documentation entry; a validation test.
Out of scope: changes to existing resources; changes to existing pdb keys (mappings, publications); changes to externally sourced sections (for example MIRIAM-owned data); changes to the MIRIAM importer; a new prefix for FURNA.

## Assumptions
- The constants module already defines a data directory constant and an ORCID regular-expression constant. Reuse both; do not redefine them.
- No repository code reads the legacy curated_papers.csv. The validation test is the only consumer of the new TSV.
- The validation test runs from the repository root with the package installed.
- The curator ORCID and curator notes come from the task's source metadata file (files.json). Copy them from that source. Do not derive them from the pull request body or invent them.

## Terminology
- Curated row: one line of the curated-papers TSV describing one candidate paper (one PubMed identifier).
- relevancy_type vocabulary: exactly the eight member names of the CurationRelevance enumeration: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other. Matching is by member name; any other value is invalid.
- Provider: an entry in a resource's providers list, a resolver for identifiers that already belong to that resource's prefix.
- Prefix (top-level resource): an identifier namespace with its own record. A resolver for PDB identifiers is not a prefix.

## Workflows
Curation pass:
1. Each candidate paper gets exactly one curated row. The file has 20 rows in total, in the order of the table below. Add no extra rows and omit none.
2. Each row records relevant, relevancy_type, the curator ORCID, the curation date, the pull request number, and notes. Pull request number 1193 is recorded only on the two new_provider rows (PMIDs 39104285 and 39074139). The other rows leave it empty.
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

4. Exactly five rows carry a curator note, verbatim:
- 39104285: Provider for UniProt IDs, issue with curation due to multiple URI formats depending on plant species
- 39074139: Resolver for PDB IDs
- 38991851: identifiers for sharing, retrieving, and validating sample metadata. Unclear if this should be curated as a prefix, provider or a separate registry
- 39104826: Already present in the bioregistry as a provider for mesh prefix
- 39044201: Potential resource for rare diseases identifiers, but not identifier information
All other notes are empty.

FURNA provider registration:
1. Add one providers list to the top-level pdb record. The pdb record has no providers list today. The list contains exactly one entry, for FURNA. Other pdb keys stay unchanged.
2. The FURNA publication is PMID 39074139 (see Data model). Its curated row records relevancy_type new_provider and relevant 1.

## Data model
Curated-papers data file:
- Location: the data directory, named curated_papers.tsv. It replaces curation/curated_papers.csv.
- Format: UTF-8, tab-delimited, one header line, then one line per row. Every row has exactly seven fields; an empty value is an empty field.
- Header: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes, in this order, lowercase, with no surrounding spaces.
- pmid: digits only (a PubMed identifier).
- relevant: the integer 0 or 1.
- orcid: 0009-0009-5240-7463 on all 20 rows, taken from the source metadata. It must match the repository ORCID pattern. Placeholders such as all zeros are not permitted.
- date_curated: YYYY-MM-DD.
- relevancy_type: a CurationRelevance member name.
- pr_added: 1193 on the two new_provider rows only; empty on the other 18.
- notes: the five notes from Workflows item 4; empty otherwise. A non-empty note must not begin or end with a double-quote character.

FURNA provider record: a providers list that is a sibling of the existing publications list on the top-level pdb record. Do not nest it in a sub-object or in the MIRIAM-sourced section.
- code: furna
- name: furna
- description: one sentence that expands FURNA as "Functions of RNAs", describes it as a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank, and includes the "(PDB)" qualifier.
- homepage: https://seq2fun.dcmb.med.umich.edu/furna/ (the resource's own site, not a publication page).
- uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1, where $1 is the PDB identifier.
- publications: exactly one object with these fixed types and only the declared keys:
  - title: string, "FURNA: A database for functional annotations of RNA structures"
  - year: integer, 2024
  - pubmed: string, "39074139", quoted in the data file, never a bare number, because the repository's Publication schema declares pubmed as an optional string
  - pmc: string, PMC11309384
  - doi: string, 10.1371/journal.pbio.3002476
- Object keys follow the repository's sorted-key JSON convention.

## API contracts
- Constants module: expose one public path constant, CURATED_PAPERS_PATH, the path to the curated-papers TSV inside the existing data directory constant. Define it beside the other data-file path constants. Do not add it to the module's existing public-name list.
- Literature module: expose exactly these public names and list them in the module's public-name declaration:
  - COLUMNS: the ordered list of the seven column names.
  - CurationRelevance: an enumeration with a str base whose eight members are named as in Terminology.
- Enumeration values are assigned automatically and are not part of the contract. Lookup and comparison use member names, and the file stores member names.
- Each member has a one-line attribute doc-comment (a comment line beginning with a hash followed by a colon) on the line above it, stating its meaning. The API documentation depends on this form. Example: new_provider is a resolver for existing identifiers.
- No other public names are required.

## Module architecture
- Create a module named literature in the curation package, with a one-line module docstring. It contains only the column list and the enumeration type.
- Import the standard-library enum module as a module and derive the enumeration from its Enum base, matching the repository's enum usage. Do not import the Enum name directly.
- The module has no reading, writing, or validation logic. Validation lives in the test. It depends only on the standard library.
- The path constant lives in the constants module, not the curation package. The constants module must not import from the curation package.
- Delete curation/curated_papers.csv. Keep no copy. Put the TSV in the data directory, not the curation package.

## Implementation constraints
- Register FURNA only through the providers extension point of the top-level pdb record. Create no top-level FURNA prefix. Do not place it in MIRIAM-sourced or other generated sections, which importers rebuild.
- Keep the data file's existing JSON formatting, indentation, and sorted-key order so the sorted-JSON lint check passes.
- Modify no existing resource beyond adding the FURNA provider and its curation data.
- Type the FURNA publication fields as stated in Data model. Write no publication identifier as a bare number.

## Dependencies
- No new third-party packages. The only standard-library dependency is the enumeration module. Reuse the existing ORCID pattern constant; do not copy the pattern into the new module or the test.

## Naming
- Provider code and name: lowercase furna, not FURNA.
- Enumeration member names and relevancy_type values: lowercase snake_case.
- Column names: lowercase snake_case.
- File name: curated_papers.tsv.

## Validation
Each curated row must satisfy all of these:
- pmid is non-empty and all digits.
- relevant is exactly "0" or "1".
- relevancy_type is exactly one CurationRelevance member name. Blank or undefined values are invalid.
- orcid matches the repository ORCID pattern.
- date_curated parses as YYYY-MM-DD.
- pr_added is empty or all digits.
- notes, if non-empty, does not begin or end with a double-quote character. Do not wrap notes in quotes.
- The header matches the seven column names exactly, in order.

## Error handling
- The bioregistry data must still load at package import. A provider or publication entry that fails schema validation under pydantic 1 or pydantic 2 is a defect, even if the row-level TSV validation passes.

## Logging
- No logging is required.

## Documentation
- Add a section titled "Semi-automated Literature Curation" to the curation documentation source, after the Bulk Import section, using the same heading style as Bulk Import.
- The underline must be exactly 34 characters, the title's length. A shorter underline breaks the documentation build.
- The entry uses the automodapi directive with no options for the literature module, as the Bulk Import entry does. Do not use automodule.

## Performance
- No requirement beyond existing data-loading behavior.

## Security
- No requirement. The feature adds static data and a schema only.

## Reliability
- The FURNA publication must validate against the existing publication schema under both pydantic 1 and pydantic 2, so importing the package succeeds under either. A bare numeric pubmed value breaks import under pydantic 2 and is not acceptable.

## Usability
- No requirement beyond the documentation entry.

## Compatibility
- Removing the legacy CSV affects no code, since none reads it.
- Existing pdb keys and all other resources are unchanged, so existing identifier resolution is unchanged.

## Operations
- No operational requirement.

## Maintainability
- Every line in the new schema module and the new test module is at most 100 characters, the black line length in the repository configuration. Wrap long assertion messages and expressions instead of extending lines.
- The new Python files pass the repository's black-based lint (flake8-black) without reformatting.

## Behavioral acceptance criteria
- The validation test for the curated-papers TSV passes.
- The data file has exactly 20 rows matching the Workflows table and the Data model header.
- Every row has the orcid 0009-0009-5240-7463. No placeholder appears.
- The five notes from Workflows item 4 appear verbatim on their rows; all other notes are empty.
- pr_added is 1193 on exactly the two new_provider rows and empty on the other 18.
- The top-level pdb record gains a providers list with exactly one entry, furna. Other pdb keys are unchanged. No top-level furna prefix exists.
- The furna publication has the string pubmed "39074139" and the integer year 2024. No publication object in the new provider contains a bare numeric identifier.
- Resolving a PDB identifier through the furna provider substitutes it into uri_format, yielding the FURNA pdb.cgi URL.
- The curated-papers module and path constant import without error, and the bioregistry package imports under pydantic 1 and pydantic 2.
- No line in the new Python files exceeds 100 characters.

## Test requirements
- Add tests/test_curated_papers.py with one test case class, TestTSV, and one test method, test_tsv_file.
- The test reads the TSV at the path constant with a tab delimiter and validates every row against the Validation rules, each row as a subtest.
- The test imports COLUMNS and CurationRelevance from the literature module, the path constant, and the ORCID pattern from the constants module.
- A commented-out prefix check is not required.
