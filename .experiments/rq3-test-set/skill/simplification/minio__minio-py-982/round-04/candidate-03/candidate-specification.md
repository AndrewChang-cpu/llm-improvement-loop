Bucket and object tag APIs

## API contracts
- Add six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name, object_name, then version_id (default None); set_object_tags also takes tags.
- Run the existing bucket-name and non-empty-string object checks. Set methods raise ValueError "tags must be Tags type" unless tags is a Tags instance from either factory.
- Get methods return Tags built with Tags.fromxml, or None. Delete and set methods return nothing.
- Delete sends DELETE without a body, get sends GET, set sends PUT with the marshalled body plus a Content-MD5 header from the existing MD5 helper.
- Object methods add a versionId query key only when version_id is truthy. Every tagging request adds a tagging query key with an empty value.
- Tags gains classmethods new_bucket_tags and new_object_tags, returning empty bucket and object Tags; object Tags allow 10 entries.
- Tagging wraps the Tags passed to its constructor; read-only property tags returns it, or None.
- Tagging.fromxml returns tags None when TagSet is missing or empty; otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to Minio. Bucket methods go after set_bucket_lifecycle; object methods go after remove_objects, before _list_objects. Add Tags and Tagging imports.
- minio/commonconfig.py: add the two classmethods after __setitem__, before fromxml, without importing tagging or api.
- minio/tagging.py: new module holding only Tagging, with a matching license header; imports limited to Tags and XML helpers.

## Implementation constraints
- Reuse the existing request method, checks, MD5 helper, and XML helpers; build no XML by hand in api.py.
- Pass a Tagging instance, not an ElementTree element, to marshal, which calls its toxml method.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order (commonconfig before credentials; tagging between sse and thread_pool).

## Data model
- Tagging root: default-namespace Tagging element built with the xml Element helper. Non-empty tags add one TagSet child of Tags.toxml entries; empty tags add none.

## Workflows
1. Run checks before any request: bucket name, object name for object methods, then Tags type for set methods.
2. Get methods return None on NoSuchTagSet, re-raise other S3Errors, and return None for None parsed tags; other methods propagate S3Error unchanged.

## Documentation
- Docstrings match neighbors, including :return: on get methods.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", and the same with "an object" for object methods. Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md: bucket rows in column 1 after set_bucket_lifecycle; object rows in column 2 after select_object_content; ordered delete, get, set, with matching sections.
- examples/: six files matching neighbors. Setters use the matching factory with "Project" set to "Project One" and "User" to "jsmith"; getters assign the result to tags.

## Test requirements
- Add TaggingTest with method test_tagging in tests/unit/tagging.py without editing existing test modules.
- test_tagging checks: marshalling a Tagging wrapping Tags with the Project and User values; unmarshalling key1/value1 and key2/value2, then marshalling again; no-TagSet input yielding tags None; a new_object_tags Tags raising ValueError on its eleventh entry.
