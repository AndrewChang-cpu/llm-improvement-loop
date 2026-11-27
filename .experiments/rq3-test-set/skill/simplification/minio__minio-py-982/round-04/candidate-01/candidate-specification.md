Bucket and object tag APIs

## API contracts
- Six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name, object_name, and version_id last (default None); set_object_tags also takes tags.
- Set methods raise ValueError "tags must be Tags type" unless tags is a Tags instance from either factory.
- Get methods return Tags.fromxml output or None; delete and set methods return nothing.
- Delete sends DELETE without a body, get sends GET, set sends PUT with the marshalled body.
- Object methods add a versionId query key only when version_id is truthy. Tagging requests always add a tagging query key with an empty value.
- Set methods send a Content-MD5 header from the existing MD5 helper over the body.
- Tags classmethods new_bucket_tags and new_object_tags return empty bucket and object Tags; object Tags allow 10 entries.
- Tagging wraps the Tags given to its constructor; read-only property tags returns it or None.
- Tagging.fromxml returns tags None when TagSet is missing or has no Tag children; otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods and Tags and Tagging imports. Bucket methods go after set_bucket_lifecycle; object methods go after remove_objects, before _list_objects.
- minio/commonconfig.py: add the two classmethods after __setitem__, before fromxml, without importing tagging or api.
- minio/tagging.py: new module with only Tagging, a license header, and imports limited to Tags and XML helpers.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse existing request method, checks, MD5 and XML helpers; build no XML by hand in api.py.
- Pass a Tagging instance, not an ElementTree element, to marshal; read Tagging.tags as a property.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Tagging root is a default-namespace element named Tagging. Non-empty tags add one TagSet child holding Tags.toxml entries; empty tags add none.
- Keep isort and autopep8 conventions (commonconfig before credentials; tagging between sse and thread_pool).

## Workflows
1. Run checks before any request: bucket name, object name for object methods, then Tags type for set methods.
2. Get methods return None on S3Error code NoSuchTagSet, re-raise other S3Errors, and return None when parsed tags are None. Delete and set let S3Error propagate.

## Documentation
- Docstrings match neighbors, with :return: on get methods.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", and the same with "an object" for object methods. Factories: "Create new bucket tags." and "Create new object tags."
- docs/API.md: bucket rows in column 1 after set_bucket_lifecycle, object rows in column 2 after select_object_content, each ordered delete, get, set.
- examples/: six files matching neighbors. Setters use the matching factory with "Project" set to "Project One" and "User" to "jsmith", then call the setter on "my-bucketname" or "my-objectname". Getters assign the result to tags.

## Test requirements
- Add TaggingTest, a unittest TestCase with method test_tagging, in tests/unit/tagging.py; do not edit existing test modules.
- test_tagging checks: marshalling a Tagging wrapping Tags with Project "Project One" and User "jsmith"; round-tripping key1/value1 and key2/value2; a document without TagSet yields tags None; a new_object_tags Tags raises ValueError on its eleventh entry.
