# Bucket and object tagging: set, get, and delete

## Data model
- Root `Tagging` in the S3 namespace, with optional `TagSet` and `Tag` children holding `Key` and `Value`, written by `Tags.toxml`.
- Omit `TagSet` when tags are None or empty; empty Tags is allowed.

## API contracts
- Module `minio.tagging`, class `Tagging`: the constructor stores `tags`, exposed as a read-only property.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or a `Tag` under it; otherwise `Tags.fromxml` parses `TagSet`.
- `Tagging.toxml`: ignores its argument and returns a new `Tagging` root.
- Module `minio.commonconfig`, class `Tags`: classmethod `new_bucket_tags` returns an empty `Tags` with the bucket limit, docstring "Create new bucket tags."; classmethod `new_object_tags` returns an empty `Tags` with the object limit and object flag True, docstring "Create new object tags."
- Class `Minio`, exact names and parameter order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: same parameters; returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation: `check_bucket_name` on `bucket_name`; object methods also call `check_non_empty_string` on `object_name`; set methods raise ValueError "tags must be Tags type" unless tags is a `Tags`.
- Getters return the unmarshalled `tags` property and re-raise S3Error codes other than NoSuchTagSet.
- Object methods send `versionId` only when `version_id` is truthy.

## Implementation constraints
- Serialize by marshalling a `Tagging` built from tags, passing a `toxml` object rather than an ElementTree element; parse responses by unmarshalling as `Tagging`.
- Use existing `marshal` and `unmarshal` from `.xml`; add no `ET` calls or helpers to `minio/api.py`.
- Send requests only through `_execute` with an empty `tagging` query parameter.
- Send Content-MD5 on every PUT, computed by `md5sum_hash` over the body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged.

## Module architecture
- `minio/tagging.py`: new file with `Tagging`, the license header, and docstring "Tagging for bucket and object."; imports `Tags`, and `Element`, `SubElement`, `find`.
- `minio/commonconfig.py`: the two `Tags` classmethods go after `__setitem__`.
- `minio/api.py`: six methods after `set_bucket_lifecycle`, in the order listed above.

## Documentation
- Docstrings use the reST style of `set_bucket_lifecycle`.
- `docs/API.md`: six index rows; bucket sections after `set_bucket_lifecycle`, object sections before "## 4. Presigned operations".
- `examples/`: six files named `<operation>_<bucket|object>_tags.py`, modeled on `examples/get_bucket_lifecycle.py`.

## Test requirements
- New `tests/unit/tagging.py`: class `TaggingTest`, method `test_tagging`, with the header copied from `tests/unit/versioningconfig.py`.
- Build `Tags` with `Project` = "Project One" and `User` = "jsmith"; marshal a `Tagging` wrapping it.
- Unmarshal a `TagSet` document with two key/value pairs, marshal the result, expect no exception.
