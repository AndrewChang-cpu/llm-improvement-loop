Bucket and object tag APIs

## API contracts
- Add six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name, object_name, then version_id (default None); set_object_tags also takes tags.
- Use the existing bucket-name and non-empty object-name checks. Set methods raise ValueError "tags must be Tags type" unless tags is a Tags instance from either factory.
- Get methods return Tags.fromxml output or None. Delete and set methods return nothing.
- Delete sends DELETE without a body, get sends GET, set sends PUT with the marshalled body.
- Object methods add versionId query key only when version_id is truthy. All tagging requests add tagging query key with empty value.
- Set methods send a Content-MD5 header from the existing MD5 helper over the body.
- Tags gains classmethods new_bucket_tags and new_object_tags returning empty bucket and object Tags; object Tags allow 10 entries.
- Tagging wraps its constructor's Tags; read-only property tags returns it, or None.
- Tagging.fromxml returns tags None when TagSet is missing or has no Tag children; otherwise parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to Minio. Bucket methods go after set_bucket_lifecycle; object methods go after remove_objects, before _list_objects. Add Tags and Tagging imports.
- minio/commonconfig.py: add the two classmethods after __setitem__, without importing tagging or api.
- minio/tagging.py: new module holding only Tagging, with matching license header; imports limited to Tags and XML helpers.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse existing request method, checks, MD5 helper, and XML helpers; build no XML by hand in api.py.
- Pass a Tagging instance to marshal, not an ElementTree element. Read Tagging.tags as a property.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order and autopep8 defaults.

## Data model
- Tagging root is a default-namespace element named Tagging. Non-empty tags add one TagSet child holding Tags.toxml entries; empty tags add no children.

## Workflows
1. Run checks before any request: bucket name, then object name for object methods, then the Tags type check for set methods.
2. Get methods return None on S3Error code NoSuchTagSet, re-raise other S3Errors, and return None when parsed tags are None.
3. Delete and set methods let S3Error propagate unchanged.

## Documentation
- Docstrings follow neighbors: summary, :param: per parameter, :return: for get methods.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", and the same with "an object" for object methods. Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md: add bucket rows after set_bucket_lifecycle and object rows after select_object_content, each in order delete, get, set.
- examples/: six files, one per method, matching neighbors. Setters set "Project" to "Project One" and "User" to "jsmith".

## Test requirements
- Add TaggingTest with method test_tagging in tests/unit/tagging.py. Do not edit existing test modules.
- test_tagging checks: marshalling a Tagging wrapping those two tags; unmarshalling key1/value1 and key2/value2, then marshalling the result; unmarshalling a document with no TagSet, expecting tags None; and a new_object_tags Tags raising ValueError on its eleventh entry.
