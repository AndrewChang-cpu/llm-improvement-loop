Bucket and object tag APIs

## API contracts
- Add six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags. Object methods take bucket_name and object_name; set_object_tags also takes tags after object_name. All object methods take version_id last, defaulting to None.
- Check bucket_name with the existing bucket-name check. Object methods also check object_name with the existing non-empty-string check. Run all checks before any request.
- Set methods: if tags is not a Tags instance, raise ValueError with the exact message "tags must be Tags type". Accept any Tags instance, whichever factory created it.
- Get methods return a Tags built with Tags.fromxml from the response, or None (see Workflows). Delete and set methods return nothing.
- Delete methods send DELETE without a body, get methods send GET, and set methods send PUT with the marshalled body.
- Object methods add the query key versionId only when version_id is truthy.
- Every tagging request includes the query key tagging with an empty value.
- Set methods send a Content-MD5 header, computed with the existing MD5 helper over the body, for both variants.
- Tags gains public classmethods new_bucket_tags (empty bucket Tags) and new_object_tags (empty object Tags, limit of 10 entries).
- Tagging (minio.tagging.Tagging) wraps one Tags object, passed to its constructor. Its read-only tags property returns the wrapped object, or None.
- Tagging.fromxml returns tags None when the TagSet element is missing or has no Tag children. Otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods and the Tags and Tagging imports. Bucket methods go after set_bucket_lifecycle. Object methods go after remove_objects, before the private _list_objects method.
- minio/commonconfig.py: add the two Tags classmethods after __setitem__ and before fromxml.
- minio/tagging.py: new module containing only the Tagging class, with a license header matching its neighbors.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse the existing request method, bucket and object checks, MD5 helper, and XML marshal and unmarshal helpers. Add no second XML path and no hand-built XML in api.py.
- Pass a Tagging instance to marshal, never an ElementTree element, because marshal calls the object's toxml method.
- Read Tagging.tags as a property, not a method call.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order: commonconfig import before credentials; tagging import between sse and thread_pool.
- Format with autopep8 defaults (79 columns).

## Data model
- The Tagging root is an element named Tagging in the S3 default namespace, created with the xml module's Element helper.
- Non-empty tags: the root holds one TagSet child filled with Tags.toxml entries. Empty tags: the root has no children and no TagSet.

## Workflows
1. Each method runs its checks before any request: bucket name, then object name for object methods, then the Tags type check for set methods.
2. Get methods: return None on an S3Error whose code is NoSuchTagSet, and return None when the parsed Tagging has tags None. Re-raise other S3Errors.
3. Delete and set methods let S3Error propagate unchanged.

## Dependencies
- minio/tagging.py imports only Tags from commonconfig and the xml helpers.
- minio/commonconfig.py must not import minio/tagging.py or minio/api.py.

## Documentation
- Each method docstring has a summary line, a :param: line per parameter, and a :return: line for get methods, matching neighbors.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", "Delete tags configuration of an object.", "Get tags configuration of an object.", "Set tags configuration to an object."
- Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md index: bucket entries as three new column 1 rows after set_bucket_lifecycle, in order delete, get, set. Object entries as column 2 rows starting after select_object_content, in the same order.
- docs/API.md sections: bucket entries after set_bucket_lifecycle, object entries after remove_objects, with the same format and anchors as neighbors.
- examples/: six files, one per method, named after the method, in the neighboring format.
- Setter examples build Tags with new_bucket_tags or new_object_tags, set "Project" to "Project One" and "User" to "jsmith", then call the setter on "my-bucketname" (and "my-objectname" for object methods). Getter and deleter examples call the method on the same names; getter examples assign the result to tags.

## Test requirements
- Add TaggingTest, a unittest TestCase in tests/unit/tagging.py, with test method test_tagging.
- test_tagging marshals a Tagging wrapping Tags with "Project" set to "Project One" and "User" set to "jsmith".
- test_tagging unmarshals a Tagging document with two Tag entries (key1/value1, key2/value2), checks tags holds both, then marshals the result.
- test_tagging unmarshals a Tagging document with no TagSet and checks tags is None.
- test_tagging checks that a Tags from new_object_tags raises ValueError on its eleventh entry.
- Do not edit existing test modules.
