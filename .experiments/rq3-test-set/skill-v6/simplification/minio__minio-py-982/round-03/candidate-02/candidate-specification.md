# Bucket and object tagging: set, get, and delete

## Data model
- Root `Tagging` (S3 namespace) has optional `TagSet` and `Tag` children with `Key` and `Value`. Omit `TagSet` when tags are None or empty (empty `Tags` allowed).

## API contracts
- Module `minio.tagging`, class `Tagging`: constructor stores `tags`, a read-only, non-callable property.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or a `Tag` under it; otherwise `Tags.fromxml` on `TagSet`.
- `Tagging.toxml` ignores its argument and returns a new `Tagging` root.
- Module `minio.commonconfig`, class `Tags`: classmethods `new_bucket_tags` and `new_object_tags` return empty `Tags` with the bucket or object limit; the object variant sets object flag True. Docstrings: "Create new bucket tags." and "Create new object tags."
- Class `Minio` methods (exact names, parameter order):
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: same parameters; returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation: `check_bucket_name` on `bucket_name`; object methods run `check_non_empty_string` on `object_name`. Set methods raise ValueError "tags must be Tags type" unless tags is a `Tags`.
- Getters return the unmarshalled `tags` and re-raise S3Error codes other than NoSuchTagSet.
- Object methods send `versionId` only when `version_id` is truthy.

## Implementation constraints
- Marshal a `Tagging` built from tags (needs a `toxml` object, not ElementTree); parse responses by unmarshalling as `Tagging`.
- Use existing `marshal` and `unmarshal` from `.xml`; add no `ET` calls or helpers to `minio/api.py`.
- Send requests only via `_execute` with an empty `tagging` query parameter.
- Content-MD5 on every PUT: `md5sum_hash` of the marshalled body.
- Leave existing `Tags` methods unchanged; add no dependency.

## Module architecture
- `minio/tagging.py`: new file with the neighbors' license header, docstring "Tagging for bucket and object.", and only `Tagging`; imports `Tags` from `.commonconfig` and `Element`, `SubElement`, `find` from `.xml`.
- `minio/commonconfig.py`: two `Tags` classmethods after `__setitem__`, before `fromxml`.
- `minio/api.py`: import `Tags` before `.credentials` and `Tagging` before `.thread_pool`; after `set_bucket_lifecycle`, before `_list_objects`, add bucket delete, get, set, then object delete, get, set.

## Documentation
- `docs/API.md`: six index rows (bucket and object columns); bucket sections after `set_bucket_lifecycle`; object sections after `remove_objects`, before "## 4. Presigned operations".
- `examples/`: six files named `<operation>_<bucket|object>_tags.py`, following `examples/get_bucket_lifecycle.py`; use `my-bucketname` and `my-objectname`. Set examples use `Project` = `Project One` and `User` = `jsmith`.

## Test requirements
- New `tests/unit/tagging.py`: lines 1-15 of `tests/unit/versioningconfig.py` verbatim; class `TaggingTest`, method `test_tagging`.
- Marshal a `Tagging` wrapping `Tags` with the example Project and User values.
- Unmarshal a `TagSet` document with two key/value pairs, marshal the result, expect no exception.
