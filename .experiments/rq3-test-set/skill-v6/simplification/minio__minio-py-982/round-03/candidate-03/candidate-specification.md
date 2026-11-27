# Bucket and object tagging

## Data model
- Root `Tagging` with optional `TagSet` and `Tag` children holding `Key` and `Value`.
- Omit `TagSet` when tags are None or empty; empty Tags is allowed.

## API contracts
- Class `Tagging` in module `minio.tagging`: stores `tags` in its constructor; `tags` is read-only.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or `Tag` under it; otherwise `Tags.fromxml` on `TagSet`.
- `Tagging.toxml`: ignores its argument (marshal passes None); returns a new `Tagging` root.
- Module `minio.commonconfig`, class `Tags`: classmethod `new_bucket_tags` returns an empty `Tags` with the bucket limit, docstring "Create new bucket tags."; classmethod `new_object_tags` returns an empty `Tags` with the object limit, docstring "Create new object tags."
- Class `Minio`, exact names and parameter order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: same parameters; returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation: `check_bucket_name` on `bucket_name`; object methods also `check_non_empty_string` on `object_name`; set methods raise ValueError "tags must be Tags type" unless `tags` is `Tags`.
- Getters re-raise S3Error codes other than NoSuchTagSet.
- Object methods send `versionId` only when `version_id` is truthy.

## Implementation constraints
- Serialize by marshalling a `Tagging` built from tags; parse responses by unmarshalling as `Tagging`.
- Reuse `marshal` and `unmarshal` from `.xml`; add no `ET` calls or tag helpers to `minio/api.py`.
- Send requests only via `_execute` with an empty `tagging` query parameter.
- Content-MD5 on every PUT: `md5sum_hash` of the marshalled body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged.

## Module architecture
- `minio/tagging.py`: new file with `Tagging`, the license header, and docstring "Tagging for bucket and object."; imports `Tags` from `.commonconfig`, and `Element`, `SubElement`, `find` from `.xml`.
- `minio/commonconfig.py`: two `Tags` classmethods after `__setitem__`, before `fromxml`.
- `minio/api.py`: import `Tags` before `.credentials` and `Tagging` before `.thread_pool`; add six methods after `set_bucket_lifecycle` and before `_list_objects`, in the order listed above.

## Documentation
- Use reST docstrings like `set_bucket_lifecycle`.
- `docs/API.md`: six index rows (bucket methods in the bucket column, object methods in the object column); bucket sections after `set_bucket_lifecycle`; object sections after `remove_objects`, before "## 4. Presigned operations".
- `examples/`: six files named `<operation>_<bucket|object>_tags.py`, following `examples/get_bucket_lifecycle.py`. Use `my-bucketname` and `my-objectname`; set examples use `Project` = `Project One` and `User` = `jsmith`.

## Test requirements
- New `tests/unit/tagging.py`: lines 1-15 of `tests/unit/versioningconfig.py` verbatim; class `TaggingTest`, method `test_tagging`.
- Build `Tags` with `Project` = "Project One" and `User` = "jsmith"; marshal a `Tagging` wrapping it.
- Unmarshal a two-pair `TagSet` document, then marshal the result without error.
