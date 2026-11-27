## Goals
1. Record a semi-automated literature curation pass (candidate papers from the bioregistry curation issue) as a typed, validated, tab-separated dataset in the data directory. Its schema (ordered columns and relevancy vocabulary) is public and imported by the validation test.
2. Register the FURNA RNA-structure resolver as a provider of the existing PDB prefix through the providers extension point. It is not a new prefix.

## Scope
In scope: a new curation schema module; a new path constant for the TSV; the TSV; removal of legacy curated_papers.csv; a new providers list on the top-level pdb record containing the FURNA entry; a documentation entry; a validation test.
Out of scope: changes to existing resources; changes to existing pdb keys (mappings, publications); changes to externally sourced sections (for example MIRIAM-owned data); changes to the MIRIAM importer; a new prefix for FURNA.

## Assumptions
- The constants module already defines a data directory constant and an ORCID regular-expression constant. Reuse both.
- No repository code reads the legacy curated_papers.csv; the validation test is the only consumer of the new TSV.
- The validation test runs from the repository root with the package installed.
- The curator ORCID and curator notes come from the task's source metadata (files.json), not the pull request body, and must not be invented.

## Terminology
- Curated row: one line of the TSV describing one candidate paper (one PubMed identifier).
- relevancy_type vocabulary: exactly the eight member names of the CurationRelevance enumeration: new_prefix, new_provider, new_publication, not_identifiers_resource, no_website, existing, unclear, irrelevant_other. Matching is by member name; any other value is invalid.
- Provider: an entry in a resource's providers list; a resolver for identifiers already belonging to that resource's prefix.
- Prefix (top-level resource): an identifier namespace with its own record. A PDB resolver is not a prefix.

## Workflows
Curation pass:
1. Each candidate paper in the issue gets exactly one curated row: 20 rows in total, no omissions or extras, in the order of the table below.
2. Each row records relevant, relevancy_type, the curator ORCID, the curation date, the pull request number, and notes. Pull request number 1193 appears only on the two new_provider rows (PMIDs 39104285 and 39074139); all other rows leave it empty.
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

4. Five rows carry a curator note, exactly as listed; every other row has an empty notes field:
- 39104285: Provider for UniProt IDs, issue with curation due to multiple URI formats depending on plant species
- 39074139: Resolver for PDB IDs
- 38991851: identifiers for sharing, retrieving, and validating sample metadata. Unclear if this should be curated as a prefix, provider or a separate registry
- 39104826: Already present in the bioregistry as a provider for mesh prefix
- 39044201: Potential resource for rare diseases identifiers, but not identifier information

FURNA provider registration:
1. Add one providers list to the top-level pdb record, which has none today. It contains exactly one entry, for FURNA, as a sibling of the existing publications list (not nested, not in the MIRIAM-sourced section). Other pdb keys stay unchanged.
2. Its publication is PMID 39074139, whose curated row records relevancy_type new_provider and relevant 1.

## Data model
Curated-papers data file:
- Location: the data directory, named curated_papers.tsv, replacing curation/curated_papers.csv.
- UTF-8, tab-delimited, one header line then one line per row. Every row has exactly seven fields; an empty value is an empty field.
- Header, in order: pmid, relevant, orcid, date_curated, relevancy_type, pr_added, notes. Names are lowercase with no surrounding spaces.
- pmid: digits only.
- relevant: 0 or 1.
- orcid: 0009-0009-5240-7463 on all 20 rows, copied from the source metadata. Placeholders such as all zeros are forbidden even if they match the pattern.
- date_curated: YYYY-MM-DD.
- relevancy_type: a CurationRelevance member name.
- pr_added: 1193 on the two new_provider rows only; empty on the other 18.
- notes: the five notes from Workflows item 4; otherwise empty. A non-empty note must not begin or end with a double quote, and is never wrapped in quotes.

FURNA provider record (a sibling of publications on the pdb record):
- code: furna
- name: furna
- description: one sentence expanding FURNA as "Functions of RNAs", describing it as a database of ligand-RNA interactions and Gene Ontology annotations for RNAs in the Protein Data Bank, including the "(PDB)" qualifier.
- homepage: https://seq2fun.dcmb.med.umich.edu/furna/ (the resource's own site, not a publication page)
- uri_format: https://seq2fun.dcmb.med.umich.edu/furna/pdb.cgi?pdbid=$1, where $1 is the PDB identifier
- publications: exactly one object, using only the declared keys with fixed types: title string "FURNA: A database for functional annotations of RNA structures"; year integer 2024; pubmed string "39074139", quoted in the data file, never a bare number, because the Publication schema declares pubmed as an optional string; pmc string "PMC11309384"; doi string "10.1371/journal.pbio.3002476".
- Object keys follow the repository's sorted-key JSON convention.

## API contracts
- Constants module: public path constant CURATED_PAPERS_PATH, the TSV path inside the existing data directory constant, defined beside the other data-file paths. It is not added to the module's existing public-name list, as in the reference.
- Literature module exposes exactly two public names, listed in its public-name declaration: COLUMNS (the ordered seven column names) and CurationRelevance (an enumeration with a str base whose eight members are named as in Terminology).
- Member values are assigned automatically and are not part of the contract. Lookup is by member name; the TSV stores member names.
- Each member has a one-line attribute doc-comment (a comment line starting with a hash followed by a colon) on the line above it stating its meaning, for example: new_provider is a resolver for existing identifiers; unclear needs follow-up discussion. This makes the generated API documentation show each meaning.

## Module architecture
- New module literature in the curation package, with a one-line module docstring. It contains only COLUMNS and CurationRelevance, with no reading, writing, or validation logic; validation lives in the test.
- Import the standard-library enum module as a module and derive from its Enum base, matching repository style. Do not import the Enum name directly. Depend only on the standard library.
- The path constant lives in the constants module, which must not import from the curation package.
- Delete curation/curated_papers.csv, keeping no copy. Place the TSV in the data directory, not the curation package.
- Reuse the existing ORCID pattern constant; do not copy the pattern into the new module or the test.

## Implementation constraints
- Register FURNA only through the providers extension point. Create no top-level FURNA prefix. Do not place it in MIRIAM-sourced or other externally generated sections, which importers rebuild.
- Keep the data file's JSON formatting, indentation, and sorted-key order so the sorted-JSON lint passes.
- Modify no existing resource beyond adding FURNA and its curation data.
- Type FURNA publication fields as in Data model; no bare numeric publication identifiers.

## Dependencies
- No new third-party packages. The only standard-library dependency is the enumeration module.

## Naming
- Provider code and name: lowercase furna.
- Enumeration members and relevancy_type values: lowercase snake_case.
- Column names: lowercase snake_case. File name: curated_papers.tsv.

## Validation
Each curated row must satisfy all of these:
- pmid is non-empty and all digits.
- relevant is exactly "0" or "1".
- relevancy_type is exactly one CurationRelevance member name; blank or undefined values are invalid.
- orcid matches the repository ORCID pattern.
- date_curated parses as YYYY-MM-DD.
- pr_added is empty or all digits.
- A non-empty notes value does not begin or end with a double quote.
- The header matches the seven column names exactly, in order.

## Error handling
- The bioregistry data must still load at package import. A provider or publication that fails schema validation under pydantic 1 or pydantic 2 is a defect, even if the TSV validation passes.

## Reliability
- The FURNA publication must validate under both pydantic 1 and pydantic 2 so that importing the package succeeds under either. A bare numeric pubmed value breaks import under pydantic 2.

## Logging
- No logging is required.

## Performance
- No requirement beyond existing data-loading behavior.

## Security
- No requirement; the feature adds static data and a schema only.

## Usability
- No requirement beyond the documentation entry.

## Compatibility
- Removing the legacy CSV affects no code, since no repository code reads it.
- Existing pdb keys and all other resources are unchanged, so existing identifier resolution is unchanged.

## Operations
- No operational requirement applies.

## Maintainability
- Every line of the new schema module and test module is at most 100 characters, the black line length in the repository configuration. Wrap long expressions and assertion messages instead of extending lines.
- The new Python files pass the repository's black-based flake8 lint without reformatting.

## Documentation
- Add a section titled "Semi-automated Literature Curation" to the curation documentation source, after the Bulk Import section, in the same heading style.
- Its heading underline must be exactly 34 characters, the title's length; a shorter underline breaks the documentation build.
- Use the automodapi directive with no options for the literature module, as the Bulk Import entry does. Do not use automodule.

## Behavioral acceptance criteria
- The TSV validation test passes.
- The data file has exactly 20 rows matching the Workflows table and the Data model header.
- Every row has orcid 0009-0009-5240-7463; no placeholder appears.
- The five notes appear verbatim; all other notes are empty.
- pr_added is 1193 on exactly the two new_provider rows and empty elsewhere.
- The pdb record gains a providers list with exactly one entry, furna; other pdb keys are unchanged; no top-level furna prefix exists.
- The furna publication has string pubmed "39074139" and integer year 2024; no publication object in the provider contains a bare numeric identifier.
- Resolving a PDB identifier through furna substitutes it into uri_format, yielding the FURNA pdb.cgi URL.
- The literature module and path constant import without error; the bioregistry package imports under pydantic 1 and pydantic 2.
- No line in the new Python files exceeds 100 characters.

## Test requirements
- Add tests/test_curated_papers.py with one test case class, TestTSV, and one test method, test_tsv_file.
- The test reads the TSV at the path constant with a tab delimiter, validating each row against Validation as a subtest.
- It imports COLUMNS and CurationRelevance from the literature module, the path constant, and the ORCID pattern from the constants module.
