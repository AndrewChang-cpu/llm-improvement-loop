Bucket and object tagging APIs

## Goals
- Add set, get, and delete operations for bucket tags and object tags on the Minio client, using the S3 tagging subresource.
- Add public factory methods on Tags creating empty bucket-scoped and object-scoped tag sets.
- Add a public Tagging document model in its own module, like the other S3 configuration documents (lifecycle, replication, versioning).

## Scope
In scope:
- Six public Minio client methods: set, get, and delete for bucket tags and object tags.
- Two factory methods on Tags.
- A new tagging module with the Tagging model.
- Documentation entries, one example file per new public method, and a unit test module for the tagging model.

Out of scope:
- Changes to the generic XML marshal and unmarshal helpers.
- Changes to limits, validation, or serialization of existing Tags entries.
- Changes to lifecycle, replication, versioning, or filter types.
- New third-party dependencies or changes to top-level exports.

## Assumptions
- The server supports S3 bucket and object tagging with GET, PUT, and DELETE on the tagging query parameter. A read of a resource without tags answers with error code NoSuchTagSet.
- Object versions are selected with the versionId query parameter.
- The request helper, shared marshal and unmarshal helpers, Tags container, and bucket-name, non-empty-string, and MD5 helpers keep current behavior.

## Terminology
- Tags: the existing dictionary-based container of key and value pairs. It has a bucket scope (at most 50 entries) or an object scope (at most 10 entries), chosen at construction.
- Tagging document: the S3 XML document with root element Tagging in the S3 namespace. It has an optional TagSet child holding one Tag element per entry; each Tag has Key and Value children.
- Empty tags: a Tags value with no entries.
- No-tags state: the server answers NoSuchTagSet, or a parsed document has no Tag elements. A document with no TagSet and a document with an empty TagSet are both in this state.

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
4. If the parsed document has at least one Tag element under TagSet, return the Tags built from them. Otherwise return None, whether TagSet is missing or empty.
5. If the server answers NoSuchTagSet, return None. Other server errors propagate.

Delete bucket tags: validate the bucket name, send a DELETE with the tagging subresource, return nothing.

Object variants follow the bucket workflows with these differences:
- Validate the object name as non-empty before sending any request.
- The request targets the object path, not the bucket path.
- Add the versionId query parameter only when a non-empty version identifier is supplied.
- Object-tag operations never send a request to the bucket path.

## Data model
- Tags: unchanged except for two new public factories, new_bucket_tags and new_object_tags, which take no arguments and return an empty Tags of the matching scope. Tags values read from a document are created with bucket scope.
- Entries read from a document are inserted through the Tags container, so the usual key and value rules apply.
- Tagging: holds one optional Tags value. An absent or empty value means no tags. It exposes the held value through a read-only attribute named tags (an attribute, not a method), which is the Tags object or None.
- Serializing Tagging produces the Tagging root element, never a child. With entries, the root contains exactly one TagSet child holding the Tag entries. With no entries, the root has no TagSet child.
- Parsing Tagging sets the held value only when at least one Tag element exists under TagSet. The decision depends on Tag presence, not on whether TagSet exists or whether the built Tags is empty. A missing TagSet must not raise an error and yields None, never an empty Tags.

## API contracts
All six operations are public methods of the existing Minio client class. No new client class is introduced.
- set_bucket_tags: parameters bucket_name and tags. Returns nothing. Raises ValueError with message 'tags must be Tags type' when tags is not a Tags instance. Accepts a Tags of either scope.
- get_bucket_tags: parameter bucket_name. Returns a Tags object when Tag entries exist, otherwise None.
- delete_bucket_tags: parameter bucket_name. Returns nothing.
- set_object_tags: parameters bucket_name, object_name, and tags, then optional version_id defaulting to none. Returns nothing. Accepts a Tags of either scope.
- get_object_tags: parameters bucket_name and object_name, then optional version_id defaulting to none. Returns a Tags object when Tag entries exist, otherwise None.
- delete_object_tags: parameters bucket_name and object_name, then optional version_id defaulting to none. Returns nothing.
- Tags factories: no parameters; each returns an empty Tags of the matching scope.
- Tagging: constructed from one Tags value or none. Provides the read-only tags attribute, a parse operation used through the shared unmarshal helper with the Tagging class, and a serialize operation used through the shared marshal helper on a Tagging instance, returning the root element described under Data model.

## Module architecture
- New module tagging contains only the Tagging model. It depends on commonconfig (for Tags) and the xml helper module.
- commonconfig receives only the two Tags factory methods. Its imports do not change.
- api: the six operations are added to the Minio class as one contiguous group directly after set_bucket_lifecycle, including the object-tag operations. None is placed in the object section. api imports Tags from commonconfig and Tagging from tagging.
- xml: no changes.
- Dependency direction: api depends on tagging, tagging depends on commonconfig, commonconfig depends on xml. Nothing in this chain imports api, and commonconfig must not import tagging.

## Implementation constraints
- Serialize request bodies by passing a Tagging instance to the shared marshal helper. Do not build tagging XML in api with direct ElementTree calls, and do not pass a raw ElementTree element to marshal, since marshal requires an object providing the serialization operation.
- Parse response bodies by calling the shared unmarshal helper with the Tagging class. Do not parse tagging XML in api with direct ElementTree calls.
- Read the tags value through the Tagging instance's attribute, not by calling it, and return it from get operations without further conversion.
- Send all requests through the existing request helper with the tagging query parameter. PUT requests carry Content-MD5.
- Do not change the signature or behavior of the existing Tags parse and serialize operations that filter and lifecycle code depend on.
- Import ordering must satisfy isort: the commonconfig import goes before the credentials import, and the tagging import goes between the sse and thread_pool imports.

## Dependencies
- No new third-party packages. The code uses the existing internal modules (xml, commonconfig, helpers) and the standard-library XML module that api already imports.
- No new import cycles.

## Naming
- Client operations: set_bucket_tags, get_bucket_tags, delete_bucket_tags, set_object_tags, get_object_tags, delete_object_tags.
- Tags factories: new_bucket_tags and new_object_tags.
- Module tagging.py containing class Tagging.
- Examples: one file per client operation in the examples directory, named after the operation.
- Test module tests/unit/tagging.py containing class TaggingTest with test method test_tagging.

## Validation
- Every operation validates bucket_name first with the existing bucket-name check.
- Object operations validate object_name with the existing non-empty-string check before any request. Empty or whitespace-only names must fail and must never become bucket-level requests.
- Set operations check that tags is a Tags instance after the name checks, raising ValueError 'tags must be Tags type'.
- Set operations do not restrict tags by scope. Count and key/value limits are enforced by Tags on insertion only.

## Error handling
- Name and type validation failures raise before any request is sent.
- Get operations return None on NoSuchTagSet and re-raise any other server error unchanged.
- A successful read with no Tag entries returns None, not an empty Tags, whether TagSet is absent or empty.
- Set and delete operations do not swallow server errors.

## Logging
- The tagging operations add no logging.

## Documentation
- tagging.py and the new test module begin with the same encoding declaration, copyright line, and Apache License 2.0 block as neighboring modules, followed by the module docstring. The license block is required.
- docs/API.md: add the six operations to the API listing table in the bucket and object sections, each with a section in the neighboring format: heading, description, parameter table, return table for get operations, and example. Object operations document version_id.
- Each public method has a docstring with description, parameters, return value where applicable, and an example, matching neighboring methods.
- Examples: one file per public operation, following the header and dummy-credential layout of existing examples. Set examples build Tags with the matching factory.

## Performance
- No requirements beyond existing request behavior.

## Security
- No new credential handling. Requests use the existing signing path.

## Reliability
- Object-tag operations act only on the object. No input may turn them into bucket-level operations.
- Read results are unambiguous: a resource with no tags, whether the server answers NoSuchTagSet or the document has no Tag entries, yields None.

## Usability
- No requirements beyond the documented method contracts.

## Maintainability
- The XML wire format is owned by tagging.py only. Request shape changes belong in api.py.

## Compatibility
- Existing Tags construction, serialization, and parsing are unchanged.
- Existing public methods and signatures are unchanged. Callers of lifecycle, filter, and other configuration types are unaffected.

## Operations
- No deployment, migration, or runtime operations are introduced.

## Behavioral acceptance criteria
- set_bucket_tags with a non-empty Tags sends a PUT with the tagging subresource. The body is a Tagging document whose TagSet lists every entry, and the request carries Content-MD5.
- set_object_tags does the same against the object path, adding versionId only when supplied.
- Each get operation returns a Tags object with the response entries, and returns None on NoSuchTagSet, when no Tag entries exist, and when TagSet is empty.
- Parsing a Tagging document whose TagSet is empty yields an absent tags value, not an empty Tags.
- Each delete operation sends a DELETE with the tagging subresource; object variants add versionId only when supplied.
- Object operations with an empty object name fail with a validation error and send nothing.
- Set operations accept a Tags of either scope and reject any other value with ValueError.
- Tags.new_bucket_tags() returns an empty bucket-scoped Tags; Tags.new_object_tags() returns an empty object-scoped Tags.
- Serializing Tagging with empty tags produces a root with no TagSet child; with entries, the root contains a TagSet child.
- The FAIL_TO_PASS test tests/unit/tagging.py::TaggingTest::test_tagging imports minio.tagging.Tagging and passes.

## Test requirements
- tests/unit/tagging.py has TaggingTest and test_tagging. The test builds a Tags with two entries, wraps it in Tagging, and serializes it. It then parses an S3-namespace Tagging document with two Tag entries and serializes the result. It checks the round trip, including the Tagging root and TagSet child.
- It also checks that parsing a Tagging document with an empty TagSet, and one with no TagSet, yields an absent tags value.
- Assertions use the nose.tools eq_ helper, as neighboring unit tests do. The class still derives from unittest TestCase.
- Existing unit test modules must continue to pass, and the isort check must pass.
