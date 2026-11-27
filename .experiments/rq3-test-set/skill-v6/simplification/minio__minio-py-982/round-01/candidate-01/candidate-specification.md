# Bucket and object tagging: set, get, and delete

## Data model
- Root `Tagging` in the S3 namespace; optional `TagSet` child; `Tag` children with `Key` and `Value`, written by `Tags.toxml`.
- Omit `TagSet` when tags are None or empty; empty Tags is allowed.
- Keep `Tagging` as the root; never make `TagSet` the root.

## API contracts
- Module `minio.tagging`, class `Tagging`: constructor takes and stores `tags`. Read-only property `tags` returns it.
- `Tagging.fromxml` takes an element. `tags` is None without a `TagSet` child or a `Tag` under it; otherwise it is `Tags.fromxml` applied to `TagSet`.
- `Tagging.toxml` ignores its argument (marshal passes None) and returns a new `Tagging` root.
- Module `minio.commonconfig`, class `Tags`: classmethod `new_bucket_tags` returns an empty `Tags` with the bucket limit, docstring "Create new bucket tags."; classmethod `new_object_tags` returns an empty `Tags` with the object limit (object flag True), docstring "Create new object tags."
- Class `Minio` public methods, exact names and parameter order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: same parameters; returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation: `check_bucket_name` on `bucket_name`; object methods then `check_non_empty_string` on `object_name`; set methods then raise ValueError "tags must be Tags type" unless tags is a `Tags` instance.
- Getters return the `tags` property of the unmarshalled `Tagging`, and re-raise any S3Error whose code is not NoSuchTagSet.
- Object methods add the `versionId` query parameter only when `version_id` is truthy.

## Implementation constraints
- Serialize by marshalling a `Tagging` built from tags; parse by unmarshalling the response body as `Tagging`.
- Marshal needs an object with `toxml`; an ElementTree element raises AttributeError.
- Use existing `marshal` and `unmarshal` from `.xml`; add no new XML helpers in `minio/api.py`.
- Send requests only through existing `_execute`, with `tagging` as an empty-string query parameter.
- Every PUT sends Content-MD5 of the marshalled body via `md5sum_hash`.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged. Add no dependency; do not edit `minio/__init__.py`.

## Module architecture
- `minio/tagging.py`: new file with only `Tagging`, the license header, and docstring "Tagging for bucket and object." Imports `Tags` from `.commonconfig` and `Element`, `SubElement`, `find` from `.xml`.
- `minio/commonconfig.py`: two `Tags` classmethods after `__setitem__`, before `fromxml`.
- `minio/api.py`: import `Tags` before the `.credentials` import and `Tagging` before the `.thread_pool` import.
- `minio/api.py`: six methods after `set_bucket_lifecycle`, before `_list_objects`; bucket methods first, each group ordered delete, get, set.

## Documentation
- Docstrings follow `set_bucket_lifecycle`: summary, `:param` lines, `:return:` on getters, and an `Example::` block.
- `docs/API.md`: six index table rows, bucket methods in the bucket column and object methods in the object column; bucket sections after `set_bucket_lifecycle`; object sections after `remove_objects`, before "## 4. Presigned operations".
- `examples/`: six files `delete_bucket_tags.py`, `get_bucket_tags.py`, `set_bucket_tags.py`, `delete_object_tags.py`, `get_object_tags.py`, `set_object_tags.py`, copying the header and dummy values of `examples/get_bucket_lifecycle.py`.
- Examples use bucket `my-bucketname`, object `my-objectname`, and, for set examples, tags `Project` = `Project One` and `User` = `jsmith`.

## Test requirements
- New `tests/unit/tagging.py` copies lines 1-15 of `tests/unit/versioningconfig.py` verbatim; class `TaggingTest`, method `test_tagging`.
- Build `Tags` with `Project` = "Project One" and `User` = "jsmith"; marshal a `Tagging` wrapping it.
- Unmarshal `Tagging` from a document with a `TagSet` holding key1/value1 and key2/value2; marshal it; expect no exception.
- Do not modify or delete existing unit tests.
