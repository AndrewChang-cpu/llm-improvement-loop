# Bucket and object tagging: set, get, and delete

## Data model
- Tagging document: root `Tagging` in the S3 namespace, optional `TagSet`, `Tag` children with `Key` and `Value` (written by `Tags.toxml`).
- Omit `TagSet` when tags are None or empty; empty Tags is allowed.
- The root stays `Tagging`; never make `TagSet` the root.

## API contracts
- Module `minio.tagging`, class `Tagging`: constructor stores `tags`; `tags` is a read-only property, not callable.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or `Tag` under it; otherwise `Tags.fromxml` on `TagSet`.
- `Tagging.toxml`: ignores its argument (marshal passes None); returns a new `Tagging` root per Data model.
- Module `minio.commonconfig`, class `Tags`: classmethod `new_bucket_tags` returns an empty `Tags` with the bucket limit, docstring "Create new bucket tags."; classmethod `new_object_tags` returns an empty `Tags` with the object limit (object flag True), docstring "Create new object tags."
- Class `Minio`, exact names and parameter order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation: `check_bucket_name` on `bucket_name`; object methods then `check_non_empty_string` on `object_name`; set methods then raise ValueError "tags must be Tags type" unless tags is a `Tags`.
- Getters return the unmarshalled `Tagging`'s `tags` property (do not call it) and re-raise S3Error codes other than NoSuchTagSet.
- Object methods add the `versionId` query parameter only when `version_id` is truthy.

## Implementation constraints
- Serialize by marshalling a `Tagging` built from tags; parse responses by unmarshalling as `Tagging`.
- Marshal needs an object with `toxml`, never an ElementTree element (AttributeError).
- Use existing `marshal`/`unmarshal` from `.xml`; add no `ET.tostring`, `ET.fromstring`, or tag helpers in `minio/api.py`.
- Send requests only via existing `_execute`, with `tagging` as an empty-string query parameter.
- Content-MD5 on every PUT: `md5sum_hash` of the marshalled body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged.
- Add no dependency; do not edit `minio/__init__.py`.

## Module architecture
- `minio/tagging.py`: new file with only `Tagging`, using the neighbors' license header and docstring "Tagging for bucket and object."; imports `Tags` from `.commonconfig`, and `Element`, `SubElement`, `find` from `.xml`.
- `minio/commonconfig.py`: two `Tags` classmethods after `__setitem__`, before `fromxml`.
- `minio/api.py`: import `Tags` from `.commonconfig` before `.credentials`; import `Tagging` from `.tagging` before `.thread_pool`.
- `minio/api.py`: six methods after `set_bucket_lifecycle` and before `_list_objects`: bucket delete, get, set, then object delete, get, set.

## Documentation
- Method docstrings: reST style of `set_bucket_lifecycle` (summary, `:param` lines, `:return:` on getters, `Example::` block).
- `docs/API.md`: six index rows (bucket methods in the bucket column, object methods in the object column); bucket sections after `set_bucket_lifecycle`; object sections after `remove_objects`, before "## 4. Presigned operations"; neighbors' format.
- `examples/`: six new files `delete_bucket_tags.py`, `get_bucket_tags.py`, `set_bucket_tags.py`, `delete_object_tags.py`, `get_object_tags.py`, `set_object_tags.py`; header and dummy values like `examples/get_bucket_lifecycle.py`.
- Examples use bucket `my-bucketname` and object `my-objectname`; set examples build tags via the matching factory with `Project` = `Project One`, `User` = `jsmith`.

## Test requirements
- New `tests/unit/tagging.py`: lines 1-15 of `tests/unit/versioningconfig.py` copied verbatim (including `# (C) 2020 MinIO, Inc.`); class `TaggingTest`, method `test_tagging`.
- Build `Tags` with `Project` = "Project One" and `User` = "jsmith"; marshal a `Tagging` wrapping it.
- Unmarshal a `TagSet` document with key1/value1 and key2/value2, marshal the result, expect no exception.
- Keep existing unit tests unchanged.
