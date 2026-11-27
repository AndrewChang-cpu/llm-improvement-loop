# Bucket and object tagging: set, get, and delete

## Data model
- Root `Tagging` with optional `TagSet` of `Tag` children that have `Key` and `Value`.
- Omit `TagSet` when tags are None or empty; empty Tags is allowed. The root is always `Tagging`.

## API contracts
- Module `minio.tagging`, class `Tagging`: `tags` is a read-only property, not callable.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or a `Tag` under it; otherwise `Tags.fromxml` on `TagSet`.
- `Tagging.toxml`: ignores its argument (marshal passes None) and returns a new `Tagging` root.
- Module `minio.commonconfig`, class `Tags`: classmethods `new_bucket_tags` and `new_object_tags` return empty `Tags` with the bucket or object limit (object flag True), with docstrings "Create new bucket tags." and "Create new object tags."
- Class `Minio`, exact names and parameter order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation: `check_bucket_name` on `bucket_name`; object methods then `check_non_empty_string` on `object_name`; set methods then raise ValueError "tags must be Tags type" unless tags is a `Tags`.
- Getters return the unmarshalled `Tagging`'s `tags` property and re-raise S3Error codes other than NoSuchTagSet.
- Object methods add the `versionId` query parameter only when `version_id` is truthy.

## Implementation constraints
- Serialize by marshalling a `Tagging` built from tags; parse responses by unmarshalling as `Tagging`. Marshal a `Tagging`, not an ElementTree element.
- Use existing `marshal` and `unmarshal` from `.xml`; add no XML helpers to `minio/api.py`.
- Send requests only through existing `_execute`, with `tagging` as an empty-string query parameter.
- Set Content-MD5 on every PUT using `md5sum_hash` of the marshalled body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged. Add no dependency; do not edit `minio/__init__.py`.

## Module architecture
- `minio/tagging.py`: new file with only `Tagging`, the neighbors' license header, and docstring "Tagging for bucket and object."; imports `Tags` from `.commonconfig` and `Element`, `SubElement`, `find` from `.xml`.
- `minio/commonconfig.py`: the two `Tags` classmethods after `__setitem__`, before `fromxml`.
- `minio/api.py`: import `Tags` before `.credentials` and `Tagging` before `.thread_pool`; add six methods between `set_bucket_lifecycle` and `_list_objects`, bucket delete, get, set, then object delete, get, set.

## Documentation
- Method docstrings follow `set_bucket_lifecycle` reST style, with `:return:` on getters.
- `docs/API.md`: six index rows in the matching bucket or object column; bucket sections after `set_bucket_lifecycle`; object sections after `remove_objects`, before "## 4. Presigned operations".
- `examples/`: six files named after the methods, following `examples/get_bucket_lifecycle.py`. Use `my-bucketname` and `my-objectname`; set examples build tags with the matching factory, `Project` = `Project One`, `User` = `jsmith`.

## Test requirements
- New `tests/unit/tagging.py`: copy lines 1-15 of `tests/unit/versioningconfig.py` verbatim; class `TaggingTest`, method `test_tagging`.
- Marshal a `Tagging` wrapping `Tags` built with `Project` = "Project One" and `User` = "jsmith". Unmarshal a `TagSet` document with key1/value1 and key2/value2, marshal the result, and expect no exception.
