Bucket and object tagging APIs

## Goals
- Add set, get, and delete operations for bucket tags and object tags on the Minio client, using the S3 tagging subresource.
- Add public factory methods on Tags that create empty bucket-scoped and object-scoped tag sets.
- Add a public Tagging document model in its own module, handling the tagging XML wire format like the other S3 configuration documents.

## Scope
In scope:
- Six public Minio client methods: set, get, and delete for bucket tags and object tags.
- Two factory methods on Tags.
- A new tagging module, documentation entries, one example file per new public method, and a unit test module for the tagging model.

Out of scope:
- Changes to the generic XML marshal and unmarshal helpers, to the limits, validation, or serialization of existing Tags entries, to lifecycle, replication, versioning, or filter types, and to dependencies or top-level exports.

## Assumptions
- The server implements GET, PUT, and DELETE with the tagging query parameter for buckets and objects. A read on a resource without tags answers with error code NoSuchTagSet.
- Object versions are selected with the versionId query parameter.
- The request helper, shared marshal and unmarshal helpers, Tags container, and the bucket-name, non-empty-string, and MD5 helpers keep current behavior.

## Terminology
- Tags: the existing dictionary-based container of key and value pairs. It has a bucket scope (at most 50 entries) or an object scope (at most 10 entries), chosen at construction.
- Tagging document: the S3 XML document with a Tagging root element in the S3 namespace. It has an optional TagSet child holding one Tag element per entry; each Tag has a Key and a Value child.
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
4. If the parsed document has at least one Tag element under TagSet, return a Tags object built from them. Otherwise return None.
5. If the server answers NoSuchTagSet, return None. Other server errors propagate.

Delete bucket tags: validate the bucket name, send a DELETE with the tagging subresource, and return nothing.

Object variants follow the bucket workflows with these differences:
- Validate the object name as non-empty before sending any request.
- Target the object path, never the bucket path.
- Add the versionId query parameter only when a non-empty version identifier is supplied.

## Data model
- Tags: unchanged except for two new public factories, both taking no arguments: the bucket factory returns an empty bucket-scoped Tags, and the object factory returns an empty object-scoped Tags. Tags values read from a document are created with bucket scope.
- Entries read from a document are inserted through the Tags container, so its key and value rules apply.
- Tagging: holds one optional Tags value. Its read-only attribute tags (an attribute, not a method) returns that value or None. An absent or empty value means no tags.
- Serialization of Tagging always returns the Tagging root element. With entries, the root holds exactly one TagSet child containing the Tag entries. With no entries, the root has no TagSet child.
- Parsing of Tagging sets the held value only when at least one Tag element exists under TagSet. The decision depends on Tag presence, not on whether TagSet exists or the built Tags is empty. So a missing TagSet and an empty TagSet both yield None, never an empty Tags. A missing TagSet must not raise an error.

## API contracts
All six operations are public methods of the existing Minio client class. No new client class.
- set_bucket_tags(bucket_name, tags): returns nothing. Raises ValueError with the message 'tags must be Tags type' when tags is not a Tags instance. Accepts either scope.
- get_bucket_tags(bucket_name): returns a Tags object when the response has Tag entries, otherwise None.
- delete_bucket_tags(bucket_name): returns nothing.
- set_object_tags(bucket_name, object_name, tags, version_id): version_id is optional and defaults to none. Returns nothing. Accepts either scope.
- get_object_tags(bucket_name, object_name, version_id): optional version_id defaults to none. Returns a Tags object or None under the same rule as get_bucket_tags.
- delete_object_tags(bucket_name, object_name, version_id): optional version_id defaults to none. Returns nothing.
- Tags factories: no parameters; each returns an empty Tags of the matching scope.
- Tagging: constructed from one Tags value or none. Provides the read-only tags attribute, a parse operation used through the shared unmarshal helper with the Tagging class, and a serialize operation used through the shared marshal helper on a Tagging instance, which returns the root element as described under Data model.

## Module architecture
- New module tagging contains only the Tagging model. It depends on commonconfig (for Tags) and the xml helper module.
- commonconfig receives only the two factory methods; its imports do not change and it must not import tagging.
- api: the six operations are added to the Minio class as one contiguous group directly after set_bucket_lifecycle, including the object-tag operations; none goes in the object section. api imports Tags from commonconfig and Tagging from tagging.
- xml: no changes.
- Dependency direction: api depends on tagging, tagging on commonconfig, commonconfig on xml. Nothing in this chain imports api. No new import cycles.

## Implementation constraints
- Serialize request bodies by passing a Tagging instance to the shared marshal helper. Do not pass a raw ElementTree element, and do not build tagging XML in api with direct ElementTree calls.
- Parse responses by calling the shared unmarshal helper with the Tagging class, not with direct ElementTree calls in api.
- Read the tags value through the Tagging attribute, without calling it, and return it from get operations without conversion.
- Send all requests through the existing request helper with the tagging query parameter. PUT requests carry Content-MD5.
- Do not change the signature or behavior of the existing Tags parse and serialize operations that filter and lifecycle code depend on.
- Import ordering must satisfy isort: the commonconfig import goes before the credentials import, and the tagging import goes between the sse and thread_pool imports.

## Dependencies
- No new third-party packages. Use existing internal modules and the standard-library XML module that api already imports.

## Naming
- Client operations: set_bucket_tags, get_bucket_tags, delete_bucket_tags, set_object_tags, get_object_tags, delete_object_tags.
- Tags factories: new_bucket_tags and new_object_tags.
- Module tagging.py containing class Tagging.
- Examples: one file per client operation in the examples directory, named after the operation.
- Test module tests/unit/tagging.py with a TaggingTest test case and a test_tagging test.

## Validation
- Every operation validates bucket_name first with the existing bucket-name check.
- Object operations validate object_name with the existing non-empty-string check before any request. Empty or whitespace-only names fail and are never sent as bucket-level requests.
- Set operations check that tags is a Tags instance after the name checks. They do not restrict tags by scope; Tags enforces count and key/value limits on insertion.

## Error handling
- Name and type failures raise before any request is sent.
- Get operations return None on NoSuchTagSet and re-raise any other server error unchanged. A successful read with no Tag entries returns None.
- Set and delete operations do not swallow server errors.

## Logging
- The tagging operations add no logging.

## Documentation
- tagging.py and the new test module begin with the same encoding declaration, copyright line, and Apache License 2.0 block as neighboring modules, then the module docstring. The license block is required.
- docs/API.md: add the six operations to the API listing table in the bucket and object sections, each with a section in the neighboring format: heading, description, parameter table, return table for get operations, and example. Object operations document version_id.
- Each public method has a docstring with description, parameters, return value where applicable, and an example.
- Examples: one file per operation, following the header and dummy-credential layout of existing examples. Set examples build Tags with the matching factory.

## Performance
- No requirements beyond existing request behavior.

## Security
- No new credential handling; requests use the existing signing path.

## Reliability
- Object-tag operations act only on the object. No input may turn them into bucket-level operations.
- A resource with no tags yields None, whether the server answers NoSuchTagSet or the document has no Tag entries.

## Usability
- No new requirements beyond the documented contracts.

## Maintainability
- The XML wire format is owned by tagging.py only. Request shape changes belong in api.py.

## Compatibility
- Existing Tags construction, serialization, and parsing are unchanged, as are existing public methods and signatures. Lifecycle, filter, and other configuration callers are unaffected.

## Operations
- No deployment, migration, or runtime operations.

## Behavioral acceptance criteria
- set_bucket_tags with a non-empty Tags sends a PUT with the tagging subresource. The body is a Tagging document whose TagSet lists every entry, and the request carries Content-MD5.
- set_object_tags does the same against the object path and adds versionId only when supplied.
- Each get operation returns a Tags object with the response entries, and None on NoSuchTagSet, when there are no Tag entries, or when TagSet is empty.
- Parsing a Tagging document whose TagSet is empty yields an absent tags value, not an empty Tags.
- Each delete operation sends a DELETE with the tagging subresource; object variants add versionId only when supplied.
- Object operations with an empty object name fail validation and send nothing.
- Set operations accept either scope and reject other values with ValueError.
- Tags.new_bucket_tags() returns an empty bucket-scoped Tags; Tags.new_object_tags() returns an empty object-scoped Tags.
- Serializing a Tagging with empty tags yields a root with no TagSet child; with entries, the root contains a TagSet child.
- The FAIL_TO_PASS test tests/unit/tagging.py::TaggingTest::test_tagging imports minio.tagging.Tagging and passes.

## Test requirements
- tests/unit/tagging.py with TaggingTest and test_tagging. The test builds a Tags with two entries, wraps it in Tagging, serializes it, then parses an S3-namespace Tagging document with two Tag entries and serializes the result. It checks the round trip, including the Tagging root and TagSet child.
- It also checks that parsing a Tagging document with an empty TagSet, and one with no TagSet, yields an absent tags value.
- Assertions use the nose.tools eq_ helper, as neighboring unit tests do, and the class derives from unittest TestCase.
- Existing unit test modules must still pass, and the isort check must pass.
