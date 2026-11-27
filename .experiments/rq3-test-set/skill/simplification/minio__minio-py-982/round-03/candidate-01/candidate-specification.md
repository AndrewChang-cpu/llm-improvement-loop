Bucket and object tag APIs

## API contracts
- Add six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name, object_name, and version_id last, defaulting to None; set_object_tags also takes tags.
- Bucket names use the existing bucket-name check; object names use the existing non-empty-string check. Set methods raise ValueError with "tags must be Tags type" unless tags is a Tags instance from either factory.
- Get methods return a Tags built with Tags.fromxml, or None. Delete and set methods return nothing.
- Delete sends DELETE without a body, get sends GET, and set sends PUT with the marshalled body.
- Object methods add query key versionId only when version_id is truthy. Every tagging request includes query key tagging with an empty value.
- Set methods send a Content-MD5 header from the existing MD5 helper over the body.
- Tags gains public classmethods new_bucket_tags and new_object_tags, returning empty bucket and object Tags. Object Tags allow 10 entries.
- Tagging, in minio.tagging, wraps the Tags object passed to its constructor. Its read-only tags property returns that object, or None.
- Tagging.fromxml returns tags None when TagSet is missing or has no Tag children; otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to Minio. Bucket methods go after set_bucket_lifecycle; object methods go after remove_objects and before _list_objects. Add Tags and Tagging imports.
- minio/commonconfig.py: add the two classmethods after __setitem__ and before fromxml.
- minio/tagging.py: new module with only the Tagging class and a matching license header.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse the existing request method, checks, MD5 helper, and XML marshal and unmarshal helpers. Add no second XML path or hand-built XML in api.py.
- Pass a Tagging instance to marshal, not an ElementTree element, because marshal calls the object's toxml method.
- Read Tagging.tags as a property, not a method call.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order and autopep8 defaults. minio/commonconfig.py must not import minio/tagging.py or minio/api.py; minio/tagging.py imports only Tags and the XML helpers.

## Data model
- The Tagging root is a Tagging element in the S3 default namespace. Non-empty tags add one TagSet child holding Tags.toxml entries; empty tags add no children.

## Workflows
1. Each method runs its checks before any request: bucket name, then object name, then the Tags type check for set methods.
2. Get methods return None on S3Error code NoSuchTagSet or when the parsed Tagging has tags None. All other S3Errors propagate. Delete and set methods let S3Error propagate.

## Documentation
- Docstrings have a summary, a :param: line per parameter, and a :return: line for get methods, matching neighbors.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", with "an object" for object methods. Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md: add rows and sections for the six methods in index order.
- examples/: six files matching neighbors. Setters use the matching factory with "Project" set to "Project One" and "User" set to "jsmith".

## Test requirements
- Add class TaggingTest, a unittest TestCase with method test_tagging in tests/unit/tagging.py. Do not edit existing test modules.
- test_tagging checks: marshalling a Tagging wrapping Tags with the Project and User entries; unmarshalling key1/value1 and key2/value2, checking tags holds both, then marshalling the result; unmarshalling a document with no TagSet, checking tags is None; and a new_object_tags Tags raising ValueError on its eleventh entry.
