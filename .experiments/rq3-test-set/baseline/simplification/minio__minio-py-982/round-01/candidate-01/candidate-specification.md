Bucket and object tagging APIs

## Goals
- Add set, get, and delete operations for bucket tags and object tags on the Minio client, using the S3 tagging subresource.
- Add public factory methods on Tags for empty bucket-scoped and object-scoped tag sets.
- Add a public Tagging document model in its own module, handled like the other S3 configuration documents (lifecycle, replication, versioning).

## Scope
In scope:
- Six public Minio client methods and two Tags factories.
- A new tagging module with the Tagging model.
- Documentation entries, one example file per new public method, and a unit test module for the tagging model.

Out of scope:
- Changes to the generic XML marshal and unmarshal helpers, existing Tags limits, validation, or serialization, and lifecycle, replication, versioning, or filter types.
- New third-party dependencies and changes to top-level exports.

## Assumptions
- The server implements bucket and object tagging with GET, PUT, and DELETE on the tagging query parameter. A read of a resource without tags returns the error code NoSuchTagSet.
- Object versions are selected with the versionId query parameter.
- The request helper, shared marshal and unmarshal helpers, Tags container, and bucket-name, non-empty-string, and MD5 helpers keep their current behavior.

## Terminology
- Tags: the existing dictionary-based container of key and value pairs. It has a bucket scope (at most 50 entries) or an object scope (at most 10 entries), chosen at construction.
- Tagging document: the S3 XML document with a Tagging root element in the S3 namespace. It has an optional TagSet child holding one Tag element per entry; each Tag has a Key child and a Value child.
- Empty tags: a Tags value with no entries.
- No-tags state: the server answers NoSuchTagSet, or a parsed document has no Tag elements. A missing TagSet and an empty TagSet both count.

## Workflows
Set bucket tags:
1. Validate the bucket name.
2. Check that tags is a Tags instance; if not, fail before sending any request.
3. Build a Tagging model from tags and serialize it with the shared marshal helper.
4. Send a PUT to the bucket with the tagging subresource, the body, and a Content-MD5 header holding the body's MD5.
5. Return nothing.

Get bucket tags:
1. Validate the bucket name.
2. Send a GET to the bucket with the tagging subresource.
3. Parse the response body into a Tagging model with the shared unmarshal helper.
4. If the parsed document has at least one Tag element under TagSet, return the Tags object built from them. Otherwise return None.
5. On a NoSuchTagSet server error, return None. Other server errors propagate.

Delete bucket tags: validate the bucket name, send a DELETE with the tagging subresource, and return nothing.

Object variants follow the bucket workflows with these differences:
- Validate the object name as non-empty before sending any request.
- Target the object path, never the bucket path.
- Add the versionId query parameter only when a non-empty version identifier is supplied.

## Data model
- Tags: unchanged except for two new public factories. The bucket factory returns an empty bucket-scoped Tags and the object factory returns an empty object-scoped Tags; both take no arguments. Tags read from a document are created with bucket scope.
- Entries read from a document are inserted through the Tags container, so the usual key and value rules apply.
- Tagging: holds one optional Tags value. An absent or empty value means no tags. It exposes the held value through a read-only attribute named tags, which is an attribute, not a method, and yields the Tags object or None.
- Serializing Tagging always returns the Tagging root element. With entries, the root contains exactly one TagSet child holding the Tag entries. Without entries, the root has no TagSet child.
- Parsing Tagging sets the held value only when at least one Tag element exists under TagSet. The decision depends on Tag presence, not on whether TagSet exists or whether the built Tags is empty. A missing TagSet and an empty TagSet both yield None, never an empty Tags, and a missing TagSet must not raise.

## API contracts
All six operations are public methods of the existing Minio client class; no new client class is introduced.
- set_bucket_tags: parameters bucket_name, then tags. Returns nothing. Raises ValueError with the message 'tags must be Tags type' when tags is not a Tags instance. Accepts either scope.
- get_bucket_tags: parameter bucket_name. Returns a Tags object when the response has Tag entries, otherwise None.
- delete_bucket_tags: parameter bucket_name. Returns nothing.
- set_object_tags: parameters bucket_name, object_name, tags, then optional version_id defaulting to none. Returns nothing. Accepts either scope.
- get_object_tags: parameters bucket_name, object_name, then optional version_id defaulting to none. Returns a Tags object when the response has Tag entries, otherwise None.
- delete_object_tags: parameters bucket_name, object_name, then optional version_id defaulting to none. Returns nothing.
- Tags factories: no parameters; each returns an empty Tags of the matching scope.
- Tagging: constructed from one Tags value or none. Provides the read-only tags attribute, a parse operation used through the shared unmarshal helper with the Tagging class, and a serialize operation used through the shared marshal helper on a Tagging instance.

## Module architecture
- New module tagging contains only the Tagging model. It depends on commonconfig (for Tags) and the xml helper module.
- commonconfig receives only the two factories; its imports do not change.
- api: the six operations are added to the Minio class as one contiguous group directly after set_bucket_lifecycle, including the object-tag operations. api imports Tags from commonconfig and Tagging from tagging.
- xml: no changes.
- Dependency direction: api depends on tagging, tagging depends on commonconfig, and commonconfig depends on xml. Nothing in this chain imports api, and commonconfig must not import tagging.

## Implementation constraints
- Serialize request bodies by passing a Tagging instance to the shared marshal helper. Do not build tagging XML in api with direct ElementTree calls, and do not pass a raw element to marshal.
- Parse responses by calling the shared unmarshal helper with the Tagging class. Do not parse tagging XML in api with direct ElementTree calls.
- Read the tags value through the Tagging attribute without calling it, and return it from the get operations without conversion.
- Send all requests through the existing request helper with the tagging query parameter. PUT requests carry Content-MD5.
- Do not change the signature or behavior of the existing Tags parse and serialize operations that filter and lifecycle code depend on.
- Import ordering must satisfy isort: the commonconfig import goes before the credentials import, and the tagging import goes between the sse and thread_pool imports.

## Dependencies
- No new third-party packages. Use only the existing internal modules (xml, commonconfig, helpers) and the standard-library XML module api already imports.
- No new import cycles.

## Naming
- Client operations: set_bucket_tags, get_bucket_tags, delete_bucket_tags, set_object_tags, get_object_tags, delete_object_tags.
- Tags factories: new_bucket_tags and new_object_tags.
- Module tagging.py containing class Tagging.
- Examples: one file per client operation in the examples directory, named after the operation.
- Test module tests/unit/tagging.py containing a TaggingTest test case with a test_tagging test.

## Validation
- Every operation validates bucket_name first with the existing bucket-name check.
- Object operations validate object_name with the existing non-empty-string check before any request. Empty or whitespace-only names must fail and never become bucket-level requests.
- Set operations check that tags is a Tags instance after the name checks. Set operations do not restrict tags by scope; Tags enforces count and key/value limits on insertion.

## Error handling
- Name and type failures raise before any request is sent.
- Get operations return None on NoSuchTagSet and re-raise any other server error unchanged. A successful read with no Tag entries returns None, not an empty Tags.
- Set and delete operations do not swallow server errors.

## Logging
- The tagging operations add no logging.

## Documentation
- tagging.py and the new test module begin with the same encoding declaration, copyright line, and Apache License 2.0 block as neighboring modules, followed by the module docstring. The license block is required.
- docs/API.md: add the six operations to the API listing table in the bucket and object sections, with a section for each in the neighboring format: heading, description, parameter table, return table for get operations, and example. Object operations document version_id.
- Each public method has a docstring with a description, parameters, return value where applicable, and an example, matching neighbors.
- Examples: one file per public operation, following the header and dummy-credential layout of existing examples. Set examples build Tags with the matching factory.

## Performance
- No requirements beyond existing request behavior.

## Security
- No new credential handling. Requests use the existing signing path.

## Reliability
- Object-tag operations act only on the object; no input may turn them into bucket-level operations.
- Read results are unambiguous: a resource with no tags, whether NoSuchTagSet or a document with no Tag entries, yields None.

## Usability
- No requirements beyond the documented method contracts.

## Maintainability
- The XML wire format is owned by tagging.py only. Request shape changes belong in api.py.

## Compatibility
- Existing Tags construction, serialization, and parsing behavior is unchanged, as are existing public methods and signatures. Callers of lifecycle, filter, and other configuration types are unaffected.

## Operations
- No deployment, migration, or runtime operations are introduced.

## Behavioral acceptance criteria
- set_bucket_tags with a non-empty Tags sends a PUT with the tagging subresource and a Tagging body listing every entry, with a Content-MD5 header. set_object_tags does the same on the object path, adding versionId only when supplied.
- Each get operation returns a Tags object with the response entries, or None on NoSuchTagSet, when there are no Tag entries, or when TagSet is empty.
- Parsing a Tagging document with an empty TagSet yields an absent tags value, not an empty Tags.
- Each delete operation sends a DELETE with the tagging subresource; object variants add versionId only when supplied.
- Object operations with an empty object name fail validation and send nothing.
- Set operations accept a Tags of either scope and reject other values with ValueError.
- The bucket and object factories return empty Tags of their scopes.
- Serializing Tagging with empty tags yields a root with no TagSet child; with entries, a root containing a TagSet child.
- The FAIL_TO_PASS test tests/unit/tagging.py::TaggingTest::test_tagging imports minio.tagging.Tagging and passes.

## Test requirements
- tests/unit/tagging.py with TaggingTest and test_tagging. The test builds a Tags with two entries, wraps it in Tagging, serializes it, then parses an S3-namespace Tagging document with two Tag entries and serializes the result. Check the round trip, including the Tagging root and TagSet child.
- Also check that parsing a Tagging document with an empty TagSet, and one with no TagSet, yields an absent tags value.
- Assertions use the nose.tools eq_ helper, as neighboring unit tests do; the class still derives from unittest TestCase.
- Existing unit test modules must still pass, and the isort check must pass.
