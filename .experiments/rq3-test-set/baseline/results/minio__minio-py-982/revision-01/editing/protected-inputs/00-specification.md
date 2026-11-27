Bucket and object tagging APIs

## Goals
- Add set, get, and delete operations for bucket tags and for object tags on the Minio client, using the S3 tagging subresource.
- Add public factory methods on Tags that create empty bucket-scoped and object-scoped tag sets.
- Add a public Tagging document model in its own module, so the tagging XML wire format is handled the same way as the other S3 configuration documents (lifecycle, replication, versioning).

## Scope
In scope:
- Six public methods on the Minio client: set, get, and delete for bucket tags and for object tags.
- Two factory methods on Tags.
- A new tagging module containing the Tagging document model.
- Documentation entries, one example file per new public method, and a unit test module for the tagging model.

Out of scope:
- Changes to the generic XML marshal and unmarshal helpers.
- Changes to the limits, validation rules, or serialization of existing Tags entries.
- Changes to lifecycle, replication, versioning, or filter configuration types.
- New third-party dependencies and changes to the package's top-level exports.

## Assumptions
- The server implements the S3 bucket and object tagging operations: GET, PUT, and DELETE with the tagging query parameter. It answers a read on a resource without tags with the error code NoSuchTagSet.
- Object versions are selected with the versionId query parameter.
- The existing request helper, the shared marshal and unmarshal helpers, the Tags container, and the bucket-name, non-empty-string, and MD5 helpers keep their current behavior.

## Terminology
- Tags: the existing dictionary-based container of tag key and value pairs. It has a bucket scope (at most 50 entries) or an object scope (at most 10 entries), chosen at construction.
- Tagging document: the S3 XML document whose root element is Tagging in the S3 namespace. It has an optional TagSet child that holds one Tag element per entry. Each Tag has a Key child and a Value child.
- Empty tags: a Tags value with no entries.
- No-tags state: the server answers NoSuchTagSet, or a successfully parsed document contains no Tag elements.

## Workflows
Set bucket tags:
1. Validate the bucket name.
2. Check that tags is a Tags instance. If it is not, fail before any request is sent.
3. Build a Tagging model from tags and serialize it with the shared marshal helper.
4. Send a PUT to the bucket with the tagging subresource, the serialized body, and a Content-MD5 header holding the MD5 of that body.
5. Return nothing.

Get bucket tags:
1. Validate the bucket name.
2. Send a GET to the bucket with the tagging subresource.
3. Parse the response body into a Tagging model with the shared unmarshal helper.
4. If the parsed document has Tag entries, return the Tags object built from them. If it has none, return None.
5. If the server answers with NoSuchTagSet, return None. Any other server error propagates.

Delete bucket tags: validate the bucket name, send a DELETE with the tagging subresource, and return nothing.

Object variants follow the bucket workflows with these differences:
- Validate the object name as non-empty before any request is sent.
- The request targets the object path, not the bucket path.
- When a version identifier is supplied (non-empty), add it as the versionId query parameter. When it is not supplied, do not add the parameter.
- An object-tag operation never sends a request to the bucket path.

## Data model
- Tags: the existing container is unchanged. Two new public factories are added. The bucket factory returns an empty Tags with bucket scope. The object factory returns an empty Tags with object scope. Both take no arguments. Tags values read from a document are created with bucket scope.
- Entries read from a document are inserted through the Tags container, so the usual key and value rules apply.
- Tagging: holds one optional Tags value. Absent or empty means no tags. It exposes the held value through a read-only attribute named tags. tags is an attribute, not a method. Its value is the Tags object or None.
- Serialization of Tagging: always returns the Tagging root element, never a child element. When there are entries, the root contains exactly one TagSet child holding the Tag entries. When there are no entries, the root has no TagSet child.
- Parsing of Tagging: reads the TagSet child when it exists. If TagSet is absent, or contains no Tag elements, the held value is absent. A missing TagSet must not raise an error.

## API contracts
All six operations are public methods of the Minio client class. No new client class is introduced.
- set_bucket_tags: two required parameters, bucket_name then tags. Returns nothing. Raises ValueError with the message 'tags must be Tags type' when tags is not a Tags instance. Accepts a Tags instance of either scope.
- get_bucket_tags: one parameter, bucket_name. Returns a Tags object or None.
- delete_bucket_tags: one parameter, bucket_name. Returns nothing.
- set_object_tags: parameters bucket_name, object_name, and tags, followed by an optional version_id that defaults to none. Returns nothing. Accepts a Tags instance of either scope.
- get_object_tags: parameters bucket_name and object_name, followed by an optional version_id that defaults to none. Returns a Tags object or None.
- delete_object_tags: parameters bucket_name and object_name, followed by an optional version_id that defaults to none. Returns nothing.
- Tags factories: no parameters. Each returns an empty Tags of the matching scope.
- Tagging: constructed from one Tags value or none. Provides the read-only tags attribute, a parse operation used through the shared unmarshal helper with the Tagging class, and a serialize operation used through the shared marshal helper on a Tagging instance. The serialize operation returns the root element as described under Data model.

## Module architecture
- New module tagging: contains only the Tagging model. It depends on the commonconfig module (for Tags) and the xml helper module.
- commonconfig: receives only the two factory methods on Tags. Its imports do not change.
- api: the six operations are added to the Minio class. Bucket operations go in the bucket section and object operations in the object section, next to the existing lifecycle and versioning configuration operations. api imports Tags from commonconfig and Tagging from tagging.
- xml: no changes.
- Dependency direction: api depends on tagging, tagging depends on commonconfig, and commonconfig depends on xml. Nothing in this chain imports api, and commonconfig must not import tagging.

## Implementation constraints
- Serialize the request body by passing a Tagging instance to the shared marshal helper. Do not build tagging XML in api with direct ElementTree calls. Do not pass a raw ElementTree element to marshal, because marshal requires an object that provides the serialization operation.
- Parse response bodies by calling the shared unmarshal helper with the Tagging class. Do not parse tagging XML in api with direct ElementTree calls.
- Read the tags value from the Tagging instance through its attribute. Do not call it.
- Send all requests through the existing request helper with the tagging query parameter. PUT requests carry the Content-MD5 header.
- Do not change the signature or behavior of the existing Tags parse and serialize operations that filter and lifecycle code depend on.
- Import ordering must satisfy isort: the commonconfig import goes before the credentials import, and the tagging import goes between the sse and thread_pool imports.

## Dependencies
- No new third-party packages. The new code uses the existing internal modules (xml, commonconfig, helpers) and the standard-library XML module that api already imports.
- No new import cycles.

## Naming
- Client operations: set_bucket_tags, get_bucket_tags, delete_bucket_tags, set_object_tags, get_object_tags, delete_object_tags.
- Factories on Tags: new_bucket_tags and new_object_tags.
- Module tagging.py containing class Tagging.
- Examples: one file per client operation in the examples directory, named after the operation.
- Test module tests/unit/tagging.py containing a TaggingTest test case with a test_tagging test.

## Validation
- Every operation validates bucket_name first, with the existing bucket-name check.
- Object operations validate object_name with the existing non-empty-string check before any request is sent. Empty or whitespace-only object names must fail. They must never be sent as bucket-level requests.
- Set operations check that tags is a Tags instance after the name checks, and raise ValueError with 'tags must be Tags type'.
- Set operations do not restrict tags by scope. Count and key/value limits are enforced by Tags on insertion only.

## Error handling
- Name and type validation failures raise before any request is sent.
- Get operations catch server errors. NoSuchTagSet returns None. Any other server error re-raises unchanged.
- A successful read with no Tag entries returns None, not an empty Tags.
- Set and delete operations do not swallow server errors.

## Documentation
- docs/API.md: add the six operations to the API listing table in the bucket and object sections. Add a section for each one in the same format as neighboring operations: heading, description, parameter table, return table for get operations, and an example. Object operations document version_id.
- Each public method has a docstring with a description, parameters, return value where applicable, and an example, matching neighboring methods.
- examples: one example file per public operation, following the header and dummy-credential layout of existing examples. Set examples build Tags with the matching factory.

## Reliability
- Object-tag operations act only on the object. No input may turn them into bucket-level operations.
- Read results are unambiguous: a resource with no tags yields None.

## Compatibility
- Existing Tags construction, serialization, and parsing behavior is unchanged.
- Existing public methods and their signatures are unchanged.
- Callers of lifecycle, filter, and other configuration types are unaffected.

## Behavioral acceptance criteria
- set_bucket_tags with a non-empty Tags sends a PUT with the tagging subresource. The body is a Tagging document whose TagSet lists every entry. The request carries a Content-MD5 header.
- set_object_tags does the same against the object path, adds versionId only when one is supplied, and carries a Content-MD5 header.
- Each get operation returns a Tags object with the entries from the response. It returns None on NoSuchTagSet and when the response has no Tag entries.
- Each delete operation sends a DELETE with the tagging subresource. Object variants add versionId only when one is supplied.
- Object operations with an empty object name fail with a validation error and send nothing.
- Set operations accept a Tags instance of either scope and reject any other value with ValueError.
- Tags.new_bucket_tags() returns an empty bucket-scoped Tags. Tags.new_object_tags() returns an empty object-scoped Tags.
- Serializing a Tagging with empty tags produces a Tagging root with no TagSet child. Serializing one with entries produces a Tagging root that contains a TagSet child.
- The FAIL_TO_PASS test tests/unit/tagging.py::TaggingTest::test_tagging imports minio.tagging.Tagging and passes.

## Test requirements
- Add tests/unit/tagging.py with TaggingTest and test_tagging. The test builds a Tags with two entries, wraps it in Tagging, and serializes it. It then parses a Tagging document in the S3 namespace containing two Tag entries and serializes the parsed result. The test should check the round trip, including the Tagging root and the TagSet child.
- Existing unit test modules must continue to pass.
- The isort check must pass.
