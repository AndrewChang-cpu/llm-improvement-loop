Bucket and object tagging APIs

## Scope
In scope:
- Six public Minio client methods: set, get, and delete for bucket and object tags, using the S3 tagging subresource.
- Two public factory methods on Tags, and a public Tagging document model in its own new module, handling the tagging XML wire format like other S3 configuration documents.
- A new tagging module, documentation entries, one example per new public method, and a unit test module for the tagging model.

Out of scope:
- Changes to the generic XML marshal and unmarshal helpers, to the limits, validation, or serialization of existing Tags entries, to lifecycle, replication, versioning, or filter types, and to dependencies or top-level exports.

## Assumptions
- The server implements GET, PUT, and DELETE with the tagging query parameter for buckets and objects. A read on a resource without tags answers NoSuchTagSet.
- Object versions are selected with the versionId query parameter.
- The request helper, shared marshal and unmarshal helpers, Tags container, and name and MD5 helpers keep current behavior.

## Terminology
- Tags: the existing dictionary-based container of key and value pairs, with a bucket scope (at most 50 entries) or an object scope (at most 10 entries), chosen at construction.
- Tagging document: the S3 XML document with a Tagging root element in the S3 namespace. It has an optional TagSet child holding one Tag element per entry, each with a Key and a Value child.
- No-tags state: the server answers NoSuchTagSet, or the parsed document has no Tag elements. A missing or empty TagSet both count.

## Workflows
Set bucket tags:
1. Validate the bucket name.
2. Check that tags is a Tags instance; if not, fail before sending any request.
3. Serialize a Tagging model built from tags with the shared marshal helper.
4. Send a PUT to the bucket with the tagging subresource, the body, and a Content-MD5 header holding the body's MD5.

Get bucket tags:
1. Validate the bucket name.
2. Send a GET to the bucket with the tagging subresource.
3. Parse the response body into a Tagging model with the shared unmarshal helper.
4. If the parsed document has at least one Tag under TagSet, return a Tags object built from them; otherwise return None.
5. If the server answers NoSuchTagSet, return None. Other server errors propagate.

Delete bucket tags: validate the bucket name and send a DELETE with the tagging subresource.

Object variants follow the bucket workflows with three differences: validate the object name as non-empty before sending any request; target the object path, never the bucket path; add versionId only when a non-empty version identifier is supplied.

## Data model
- Tags: unchanged except for two new factories, each taking no arguments and returning an empty Tags of the matching scope. Tags read from a document use bucket scope and are filled through the container, so its key and value rules apply.
- Tagging: holds one optional Tags value, exposed through a read-only tags attribute (not a method) that returns the value or None.
- Serializing Tagging always returns the Tagging root. With entries, the root holds exactly one TagSet child; with no entries, it has no TagSet child.
- Parsing sets the held value only when at least one Tag element exists under TagSet. Tag presence decides this, not whether TagSet exists or the built Tags is empty. A missing TagSet must not raise, and a missing or empty TagSet yields None, never an empty Tags.

## API contracts
All six operations are public methods of the existing Minio client class; no new client class.
- set_bucket_tags takes bucket_name and tags and returns nothing. When tags is not a Tags instance, it raises ValueError with the message 'tags must be Tags type'. Either scope is accepted.
- get_bucket_tags takes bucket_name and returns a Tags object when the response has Tag entries, otherwise None.
- delete_bucket_tags takes bucket_name and returns nothing.
- set_object_tags takes bucket_name, object_name, tags, and an optional version_id defaulting to none. It returns nothing and accepts either scope.
- get_object_tags takes bucket_name, object_name, and an optional version_id defaulting to none. It returns a Tags object or None, as get_bucket_tags does.
- delete_object_tags takes bucket_name, object_name, and an optional version_id defaulting to none. It returns nothing.
- Tagging is constructed from one Tags value or none. It provides the read-only tags attribute, a parse operation used through the shared unmarshal helper with the Tagging class, and a serialize operation used through the shared marshal helper.

## Module architecture
- New module tagging contains only the Tagging model, depending on commonconfig for Tags and on the xml helper module.
- commonconfig gains only the two factory methods. Its imports do not change, and it must not import tagging.
- api: the six operations are added to the Minio class as one contiguous group directly after set_bucket_lifecycle, including the object-tag operations. api imports Tags from commonconfig and Tagging from tagging.
- xml: no changes.
- Dependencies point one way: api to tagging, tagging to commonconfig, commonconfig to xml. Nothing in this chain imports api, and no import cycle may form.

## Implementation constraints
- Serialize request bodies by passing a Tagging instance to the shared marshal helper. Do not pass a raw ElementTree element or build tagging XML in api.
- Parse responses with the shared unmarshal helper and the Tagging class, not direct ElementTree calls in api.
- Read the tags value through the Tagging attribute without calling it, and return it from get operations without conversion.
- Send all requests through the existing request helper with the tagging query parameter. PUT requests carry Content-MD5.
- Do not change the signature or behavior of the existing Tags parse and serialize operations that filter and lifecycle code depend on.
- Import ordering must satisfy isort: the commonconfig import goes before the credentials import, and the tagging import goes between the sse and thread_pool imports.

## Dependencies
- No new third-party packages. Use existing internal modules and the standard-library XML module api already imports.

## Naming
- Client operations: set_bucket_tags, get_bucket_tags, delete_bucket_tags, set_object_tags, get_object_tags, delete_object_tags.
- Tags factories: new_bucket_tags and new_object_tags. Model: module tagging.py, class Tagging.
- Examples: one file per client operation in the examples directory, named after the operation.
- Tests: module tests/unit/tagging.py with a TaggingTest class and a test_tagging test.

## Validation
- Every operation validates bucket_name first with the existing bucket-name check.
- Object operations validate object_name with the existing non-empty-string check before any request. Empty or whitespace-only names fail and never become bucket-level requests.
- Set operations check that tags is a Tags instance after the name checks. They do not restrict scope; Tags enforces count and key/value limits on insertion.

## Error handling
- Name and type failures raise before any request is sent.
- Get operations return None on NoSuchTagSet and re-raise other server errors unchanged. Set and delete operations do not swallow server errors.

## Logging
- The tagging operations add no logging.

## Documentation
- tagging.py and the new test module begin with the same encoding declaration, copyright line, and Apache License 2.0 block as neighboring modules, then the module docstring. The license block is required.
- docs/API.md: add the six operations to the bucket and object sections in the neighboring format: heading, description, parameter table, return table for get operations, and example. Object operations document version_id.
- Each public method has a docstring with a description, parameters, return value where applicable, and an example.
- Examples follow the header and dummy-credential layout of existing examples. Set examples build Tags with the matching factory.

## Performance
- No requirements beyond existing request behavior.

## Security
- No new credential handling; requests use the existing signing path.

## Reliability
- Object-tag operations act only on the object. No input may turn them into bucket-level operations.

## Usability
- No new requirements beyond the documented contracts.

## Maintainability
- The XML wire format is owned by tagging.py only. Request shape changes belong in api.py.

## Compatibility
- Existing Tags construction, serialization, parsing, public methods, and signatures are unchanged. Lifecycle, filter, and other configuration callers are unaffected.

## Operations
- No deployment, migration, or runtime operations.

## Behavioral acceptance criteria
- set_bucket_tags with a non-empty Tags sends a PUT with the tagging subresource and a Tagging body listing every entry, with Content-MD5. set_object_tags does the same on the object path, adding versionId only when supplied.
- Each get operation returns a Tags object with the response entries, or None on NoSuchTagSet, when there are no Tag entries, or when TagSet is empty.
- Each delete operation sends a DELETE with the tagging subresource; object variants add versionId only when supplied.
- Object operations with an empty object name fail validation and send nothing.
- Set operations accept either scope and reject other values with ValueError.
- The bucket and object factories on Tags return empty Tags of the matching scope.
- Parsing a Tagging document with an empty TagSet yields an absent tags value, not an empty Tags.
- The FAIL_TO_PASS test tests/unit/tagging.py::TaggingTest::test_tagging imports minio.tagging.Tagging and passes.

## Test requirements
- tests/unit/tagging.py with TaggingTest and test_tagging. The test builds a Tags with two entries, wraps it in Tagging, serializes it, parses an S3-namespace Tagging document with two Tag entries, serializes the result, and checks the round trip including the Tagging root and TagSet child.
- It also checks that parsing a Tagging document with an empty TagSet, and one with no TagSet, yields an absent tags value.
- Assertions use the nose.tools eq_ helper, and the class derives from unittest TestCase, as neighboring unit tests do.
- Existing unit test modules must still pass, and the isort check must pass.
