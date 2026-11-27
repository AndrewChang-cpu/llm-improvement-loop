Bucket and object tag APIs

## API contracts
- Add six public Minio methods: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name; set_bucket_tags also takes tags after it. Object methods take bucket_name and object_name; set_object_tags takes tags after object_name. All object methods take version_id last, defaulting to None.
- Every method runs the existing bucket-name check; object methods also run the existing non-empty-string object_name check.
- Set methods: if tags is not a Tags instance, raise ValueError with message "tags must be Tags type". Accept any Tags instance regardless of factory; do not compare against the object or bucket flag.
- Get methods return a Tags built with Tags.fromxml from the response, or None. Delete and set methods return nothing.
- Delete sends DELETE without body; get sends GET; set sends PUT with the marshalled body.
- Object methods send query key versionId only when version_id is truthy.
- Every tagging request includes query key tagging with an empty value.
- Set methods send a Content-MD5 header computed with the existing MD5 helper over the body, for bucket and object variants.
- Tags gains public classmethods new_bucket_tags (empty bucket Tags) and new_object_tags (empty object Tags, limit 10 entries).
- Tagging (minio.tagging.Tagging) wraps one Tags object given to its constructor. Its tags property is read-only and returns the wrapped object, or None.
- Tagging.fromxml returns tags None when the TagSet element is missing or has no Tag children. Otherwise it parses TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to Minio, after set_bucket_lifecycle for bucket methods and after remove_objects, before _list_objects, for object methods. Add imports for Tags and Tagging.
- minio/commonconfig.py: add the two Tags classmethods after __setitem__ and before fromxml.
- minio/tagging.py: new module containing only the Tagging class, with the neighbor license header.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Reuse the existing request method, bucket and object checks, MD5 helper, and XML marshal and unmarshal helpers. Add no second XML path and no hand-built XML in api.py.
- Pass a Tagging instance to marshal, never an ElementTree element; marshal calls the object's toxml method.
- Read Tagging.tags as a property, not a call.
- Leave Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order: commonconfig import before credentials import; tagging import between sse and thread_pool imports.
- Format with autopep8 defaults (79 columns).

## Data model
- Tagging root is element Tagging in the S3 default namespace, created with the xml module's Element helper.
- Non-empty tags: root has one TagSet child, filled with Tag entries from Tags.toxml.
- Empty tags: root has no children; no TagSet is written.

## Workflows
1. Each method runs checks before any request: bucket name, then object name for object methods, then the Tags type check for set methods.
2. Get methods: on an S3Error with code NoSuchTagSet, return None; re-raise other S3Errors. If the parsed Tagging has tags None, return None.
3. Delete and set methods let S3Error propagate unchanged.

## Dependencies
- minio/tagging.py imports Tags from commonconfig and the xml helpers only.
- minio/commonconfig.py must not import minio/tagging.py or minio/api.py.

## Documentation
- Docstrings follow neighbor style: summary line, a :param: line per parameter, and a :return: line for get methods.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", "Delete tags configuration of an object.", "Get tags configuration of an object.", "Set tags configuration to an object."
- Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md index: add bucket entries as three new rows in column 1 after the set_bucket_lifecycle row, ordered delete, get, set. Add object entries in column 2, starting in the row after select_object_content, ordered delete, get, set.
- docs/API.md sections: add bucket entries after set_bucket_lifecycle and object entries after remove_objects, matching neighbor format and anchors.
- examples/: add six files, one per method, named after the method, matching neighbor format.
- Setter examples build Tags with the matching factory, set "Project" to "Project One" and "User" to "jsmith", then call the setter on "my-bucketname" (plus "my-objectname" for object methods).
- Getter and deleter examples call the method on "my-bucketname" (plus "my-objectname" for object methods); getters assign the result to tags.

## Test requirements
- Add class TaggingTest (unittest TestCase) in tests/unit/tagging.py with method test_tagging.
- test_tagging: marshal a Tagging wrapping Tags with "Project" set to "Project One" and "User" set to "jsmith".
- test_tagging: unmarshal a Tagging document with Tag entries key1/value1 and key2/value2; check tags holds both entries; marshal the result.
- test_tagging: unmarshal a Tagging document without TagSet; check tags is None.
- test_tagging: a Tags from new_object_tags raises ValueError on its eleventh entry.
- Do not edit existing test modules.
