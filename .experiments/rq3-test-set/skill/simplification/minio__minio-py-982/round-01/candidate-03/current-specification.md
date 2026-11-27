Bucket and object tag APIs

## API contracts
- Add six public methods to the Minio class: delete_bucket_tags, get_bucket_tags, set_bucket_tags, delete_object_tags, get_object_tags, set_object_tags.
- Bucket methods take bucket_name. set_bucket_tags also takes tags after bucket_name.
- Object methods take bucket_name and object_name. set_object_tags takes tags after object_name. All three object methods take version_id last, defaulting to None.
- Every method checks bucket_name with the existing bucket-name check. Object methods also check object_name with the existing non-empty-string check, before any request.
- Set methods: if tags is not a Tags instance, raise ValueError with the exact message "tags must be Tags type".
- Set methods accept any Tags instance, whichever factory created it. Do not compare against the object or bucket flag.
- Get methods return a Tags object built with Tags.fromxml from the response, or None (see Workflows). Delete and set methods return nothing.
- Delete methods send DELETE with no body. Get methods send GET. Set methods send PUT with the marshalled body.
- All three object methods use the query key versionId only when version_id is truthy. Otherwise omit it.
- Every tagging request includes the query key tagging with an empty value.
- Set methods send a Content-MD5 header computed with the existing MD5 helper over the request body, for both bucket and object variants.
- Tags gains two public classmethods: new_bucket_tags returns an empty bucket Tags; new_object_tags returns an empty object Tags (limit of 10 entries).
- Tagging (minio.tagging.Tagging) wraps one Tags object. Its constructor takes that Tags object. Its tags property is read-only and returns the wrapped object, or None.
- Tagging.fromxml returns tags None when the TagSet element is missing or has no Tag children. Otherwise it parses the TagSet with Tags.fromxml.

## Module architecture
- minio/api.py: add the six methods to the Minio class. Bucket methods go after set_bucket_lifecycle. Object methods go after remove_objects and before the private _list_objects method.
- minio/api.py: add imports for Tags and Tagging.
- minio/commonconfig.py: add the two Tags classmethods after __setitem__ and before fromxml.
- minio/tagging.py: new module containing only the Tagging class. Its license header matches its neighbors.
- tests/unit/tagging.py: new test module.

## Implementation constraints
- Use the existing request method, bucket and object checks, MD5 helper, and xml marshal and unmarshal helpers. Add no second XML path and no hand-built XML in api.py.
- Pass a Tagging instance to marshal, never an ElementTree element. marshal calls the object's toxml method, so a raw element raises AttributeError.
- Read Tagging.tags as a property. Do not call it.
- Keep Tags item validation, Tags.fromxml, and Tags.toxml unchanged.
- Keep isort order: the commonconfig import goes before the credentials import; the tagging import goes between the sse and thread_pool imports.
- Format with autopep8 defaults (79 columns).

## Data model
- The Tagging document root is the element Tagging in the S3 default namespace, created with the xml module's Element helper.
- Non-empty tags: the root has one TagSet child. The TagSet receives its Tag entries from Tags.toxml.
- Empty tags: the root has no children; no TagSet element is written.

## Workflows
1. Each method runs its checks before any request: bucket name, then object name for object methods, then the Tags type check for set methods.
2. Get methods: if the server answers with an S3Error whose code is NoSuchTagSet, return None. Re-raise any other S3Error.
3. Get methods: if the parsed Tagging has tags None, return None.
4. Delete and set methods let S3Error propagate unchanged.

## Dependencies
- minio/tagging.py imports Tags from commonconfig and the xml helpers only.
- minio/commonconfig.py must not import minio/tagging.py or minio/api.py.

## Documentation
- Each method docstring gives a summary line, a :param: line per parameter, and a :return: line for get methods, in the style of neighboring methods.
- Summaries: "Delete tags configuration of a bucket.", "Get tags configuration of a bucket.", "Set tags configuration to a bucket.", "Delete tags configuration of an object.", "Get tags configuration of an object.", "Set tags configuration to an object."
- Factory docstrings: "Create new bucket tags." and "Create new object tags."
- docs/API.md index: add the bucket entries as three new rows in column 1, after the set_bucket_lifecycle row, in order delete, get, set.
- docs/API.md index: add the object entries in column 2, starting in the row after the select_object_content row, in order delete, get, set.
- docs/API.md sections: add bucket entries after the set_bucket_lifecycle section, and object entries after the remove_objects section. Use the same format and anchor names as neighboring entries.
- examples/: add six files, one per method, named after the method, in the same format as neighboring example files.
- Setter examples build Tags with new_bucket_tags or new_object_tags, set "Project" to "Project One" and "User" to "jsmith", then call the setter on "my-bucketname" (and "my-objectname" for object methods).
- Getter and deleter examples call the method on "my-bucketname" (and "my-objectname" for object methods). Getter examples assign the result to tags.

## Test requirements
- Add class TaggingTest, a unittest TestCase, in tests/unit/tagging.py. Its test method is test_tagging.
- test_tagging: marshal a Tagging wrapping Tags with "Project" set to "Project One" and "User" set to "jsmith".
- test_tagging: unmarshal a Tagging document with two Tag entries (key1/value1, key2/value2). Check tags holds both entries. Marshal the result.
- test_tagging: unmarshal a Tagging document with no TagSet. Check tags is None.
- test_tagging: a Tags from new_object_tags raises ValueError on its eleventh entry.
- Do not edit existing test modules.
