Bucket and object tag APIs

## API contracts
- Add six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name and object_name; set_object_tags also takes tags. All object methods take version_id last, defaulting to None.
- Bucket names use the existing bucket-name check; object names use the existing non-empty-string check. Set methods raise ValueError with "tags must be Tags type" unless tags is a Tags instance from either factory.
- Get methods return a Tags built with Tags.fromxml, or None. Delete and set methods return nothing.
- Delete sends DELETE without a body, get sends GET, set sends PUT with the marshalled body.
- Object methods add query key versionId only when version_id is truthy. Every tagging request includes query key tagging with an empty value.
- Set methods send a Content-MD5 header computed with the existing MD5 helper over the body.
- Tags gains public classmethods new_bucket_tags and new_object_tags, returning empty bucket and object Tags. Object Tags allow 10 entries.
- Tagging wraps the Tags passed to its constructor. Its read-only tags property returns that object, or None.
- Tagging.fromxml returns tags None when TagSet is missing or has no Tag children; otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to Minio, bucket methods after set_bucket_lifecycle, object methods after remove_objects. Add Tags and Tagging imports.
- minio/commonconfig.py: add the two classmethods after __setitem__ and before fromxml.
- minio/tagging.py: new module containing only the Tagging class, with a license header matching its neighbors.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse the existing request method, checks, MD5 helper, and XML helpers; build no XML by hand in api.py.
- Pass a Tagging instance to marshal, not an ElementTree element, because marshal calls toxml on it.
- Read Tagging.tags as a property, not a method call.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order: commonconfig before credentials; tagging between sse and thread_pool. Format with autopep8 defaults.

## Data model
- The Tagging root is an element named Tagging in the S3 default namespace, created with the xml module's Element helper.
- Non-empty tags: one TagSet child whose Tag entries come from Tags.toxml. Empty tags: no children.

## Workflows
1. Each method runs its checks before any request: bucket name, then object name, then the Tags type check for set methods.
2. Get methods return None on S3Error code NoSuchTagSet or when the parsed Tagging has tags None. Other S3Errors re-raise.
3. Delete and set methods let S3Error propagate unchanged.

## Dependencies
- minio/tagging.py imports only Tags and the XML helpers; commonconfig.py must not import tagging.py or api.py.

## Documentation
- Docstrings follow neighbors: summary, :param: lines, and :return: for get methods.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", with "an object" for object methods. Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md: add bucket rows after set_bucket_lifecycle and object rows after select_object_content, ordered delete, get, set, with matching sections.
- examples/: six files matching neighbors. Setters build Tags with the matching factory, setting "Project" to "Project One" and "User" to "jsmith".

## Test requirements
- Add TaggingTest, a unittest class in tests/unit/tagging.py, with method test_tagging.
- test_tagging checks: marshalling a Tagging wrapping Tags with "Project" and "User" set; unmarshalling two Tag entries, checking tags holds both, then marshalling the result; unmarshalling a document with no TagSet, checking tags is None; and a new_object_tags Tags raising ValueError on its eleventh entry.
- Do not edit existing test modules.
