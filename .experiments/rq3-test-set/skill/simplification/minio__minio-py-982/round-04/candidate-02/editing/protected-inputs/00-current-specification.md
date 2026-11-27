Bucket and object tag APIs

## API contracts
- Add six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name, object_name, and version_id last (default None); set_object_tags also takes tags.
- Use the existing bucket-name check and non-empty-string object check. Set methods raise ValueError "tags must be Tags type" unless tags is a Tags instance from either factory.
- Get methods return a Tags built with Tags.fromxml, or None. Delete and set methods return nothing.
- Delete sends DELETE without a body, get sends GET, set sends PUT with the marshalled body.
- Object methods add versionId query key only when version_id is truthy. Every tagging request adds tagging query key with an empty value.
- Set methods send a Content-MD5 header from the existing MD5 helper over the body.
- Tags gains classmethods new_bucket_tags and new_object_tags, returning empty bucket and object Tags; object Tags allow 10 entries.
- Tagging wraps the Tags passed to its constructor; read-only property tags returns it, or None.
- Tagging.fromxml returns tags None when TagSet is missing or has no Tag children; otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to Minio. Bucket methods go after set_bucket_lifecycle; object methods go after remove_objects, before _list_objects. Add Tags and Tagging imports.
- minio/commonconfig.py: add the two classmethods after __setitem__, before fromxml, without importing tagging or api modules.
- minio/tagging.py: new module holding only Tagging, with a matching license header and imports limited to Tags and XML helpers.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse existing request method, checks, MD5 helper, and XML helpers; build no XML by hand in api.py.
- Pass a Tagging instance, not an ElementTree element, to marshal, which calls its toxml method. Read Tagging.tags as a property.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order (commonconfig before credentials; tagging between sse and thread_pool) and autopep8 defaults.

## Data model
- The Tagging root is a default-namespace element named Tagging, built with the xml Element helper. Non-empty tags add one TagSet child with Tags.toxml entries; empty tags add no children.

## Workflows
1. Run checks before any request: bucket name, then object name for object methods, then the Tags type check for set methods.
2. Get methods return None on S3Error code NoSuchTagSet, re-raise other S3Errors, and return None when parsed tags are None.
3. Delete and set methods let S3Error propagate unchanged.

## Documentation
- Docstrings follow neighbors: summary, :param: per parameter, :return: for get methods.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", and the same with "an object" for object methods. Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md: add bucket rows in column 1 after set_bucket_lifecycle and object rows in column 2 after select_object_content, each in order delete, get, set, with matching sections.
- examples/: six files, one per method, matching neighbors. Setters build Tags with the matching factory, set "Project" to "Project One" and "User" to "jsmith", and call the setter on "my-bucketname" or "my-objectname". Getters assign the result to tags.

## Test requirements
- Add TaggingTest, a unittest TestCase with method test_tagging, in tests/unit/tagging.py.
- test_tagging checks: marshalling a Tagging wrapping Tags with "Project" set to "Project One" and "User" set to "jsmith"; unmarshalling key1/value1 and key2/value2, then marshalling the result; unmarshalling a document with no TagSet, checking tags is None; and a new_object_tags Tags raising ValueError on its eleventh entry.
- Do not edit existing test modules.
