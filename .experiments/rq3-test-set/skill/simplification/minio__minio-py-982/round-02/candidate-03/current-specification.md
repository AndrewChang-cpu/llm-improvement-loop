Bucket and object tag APIs

## API contracts
- Add six public methods to the Minio class: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name and object_name; set_object_tags also takes tags. All object methods take version_id last, defaulting to None.
- Validate bucket_name with the existing bucket-name check. Object methods also validate object_name with the existing non-empty-string check. Validate before any request.
- Set methods: if tags is not a Tags instance, raise ValueError with the message "tags must be Tags type". Accept a Tags instance from either factory.
- Get methods return a Tags object built with Tags.fromxml, or None (see Workflows). Delete and set methods return nothing.
- Delete methods send DELETE with no body, get methods send GET, and set methods send PUT with the marshalled body.
- Object methods add the query key versionId only when version_id is truthy.
- Every tagging request includes the query key tagging with an empty value.
- Set methods send a Content-MD5 header computed with the existing MD5 helper over the body.
- Tags gains public classmethods new_bucket_tags and new_object_tags, returning empty bucket and object Tags. Object Tags allow 10 entries.
- Tagging (minio.tagging.Tagging) wraps one Tags object passed to its constructor. Its tags property is read-only and returns the wrapped object, or None.
- Tagging.fromxml returns tags None when the TagSet element is missing or has no Tag children. Otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to Minio. Bucket methods go after set_bucket_lifecycle. Object methods go after remove_objects and before _list_objects. Add imports for Tags and Tagging.
- minio/commonconfig.py: add the two classmethods after __setitem__ and before fromxml.
- minio/tagging.py: new module containing only the Tagging class, with a license header matching its neighbors.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse the existing request method, checks, MD5 helper, and XML marshal and unmarshal helpers. Add no second XML path and no hand-built XML in api.py.
- Pass a Tagging instance to marshal, never an ElementTree element, because marshal calls the object's toxml method.
- Read Tagging.tags as a property, not a method call.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order: commonconfig before credentials; tagging between sse and thread_pool.
- Format with autopep8 defaults (79 columns).

## Data model
- The Tagging root is an element named Tagging in the S3 default namespace, created with the xml module's Element helper.
- Non-empty tags: the root has one TagSet child, whose Tag entries come from Tags.toxml.
- Empty tags: the root has no children.

## Workflows
1. Each method runs its checks before any request: bucket name, then object name for object methods, then the Tags type check for set methods.
2. Get methods return None when the server answers with an S3Error whose code is NoSuchTagSet; re-raise other S3Errors. They also return None when the parsed Tagging has tags None.
3. Delete and set methods let S3Error propagate unchanged.

## Dependencies
- minio/tagging.py imports only Tags from commonconfig and the XML helpers.
- minio/commonconfig.py must not import minio/tagging.py or minio/api.py.

## Documentation
- Each method docstring has a summary line, a :param: line per parameter, and a :return: line for get methods, matching neighbors.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", and the same three with "an object" for object methods.
- Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md index: add bucket rows in column 1 after the set_bucket_lifecycle row, and object rows in column 2 after the select_object_content row, each in order delete, get, set.
- docs/API.md sections: add bucket entries after set_bucket_lifecycle and object entries after remove_objects, matching neighbor format and anchors.
- examples/: add six files, one per method, named after the method, matching neighbors.
- Setter examples build Tags with the matching factory, set "Project" to "Project One" and "User" to "jsmith", and call the setter on "my-bucketname" (or "my-objectname" too for object methods). Getter and deleter examples call the method on the same names; getter examples assign the result to tags.

## Test requirements
- Add class TaggingTest, a unittest TestCase, in tests/unit/tagging.py, with method test_tagging.
- test_tagging checks: marshalling a Tagging wrapping Tags with "Project" set to "Project One" and "User" set to "jsmith"; unmarshalling a document with two Tag entries (key1/value1, key2/value2), checking tags holds both, then marshalling the result; unmarshalling a document with no TagSet, checking tags is None; and a new_object_tags Tags raising ValueError on its eleventh entry.
- Do not edit existing test modules.
