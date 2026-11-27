# Bucket and object tagging: set, get, and delete

## Data model
- Root `Tagging` in the S3 namespace, with optional `TagSet` and `Tag` children (`Key`, `Value`) written by `Tags.toxml`. Omit `TagSet` for None or empty tags.

## API contracts
- `Tagging` in `minio.tagging` stores `tags` as a read-only property.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or a `Tag` under it; otherwise `Tags.fromxml` parses `TagSet`.
- `Tagging.toxml`: ignores its argument and returns a new `Tagging` root.
- `Tags` in `minio.commonconfig`: classmethods `new_bucket_tags` (bucket limit) and `new_object_tags` (object limit, object flag True) return empty Tags, with docstrings "Create new bucket tags." and "Create new object tags."
- `Minio` methods, exact names and order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or no `Tag` child.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: same parameters; returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation: `check_bucket_name` on `bucket_name`; object methods also check `object_name` with `check_non_empty_string`; set methods raise ValueError "tags must be Tags type" unless tags is `Tags`.
- Getters re-raise S3Error codes other than NoSuchTagSet. Object methods send `versionId` only when `version_id` is truthy.

## Implementation constraints
- Marshal a `Tagging` wrapping tags, passing its `toxml` object; parse responses by unmarshalling as `Tagging`.
- Reuse `marshal` and `unmarshal` from `.xml`; add no `ET` calls or helpers to `minio/api.py`.
- Send requests only through `_execute` with an empty `tagging` query parameter.
- Send Content-MD5 on every PUT, from `md5sum_hash` over the body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged.

## Module architecture
- `minio/tagging.py`: new file with license header, docstring "Tagging for bucket and object.", class `Tagging`; imports `Tags`, `Element`, `SubElement`, `find`.
- `minio/commonconfig.py`: add the two `Tags` classmethods after `__setitem__`.
- `minio/api.py`: add the six methods after `set_bucket_lifecycle`, in the order listed.

## Documentation
- Docstrings use reST style, like `set_bucket_lifecycle`.
- `docs/API.md`: six index rows; bucket sections after `set_bucket_lifecycle`, object sections before "## 4. Presigned operations".
- `examples/`: six `<operation>_<bucket|object>_tags.py` files modeled on `examples/get_bucket_lifecycle.py`.

## Test requirements
- New `tests/unit/tagging.py` with class `TaggingTest` and method `test_tagging`; copy header from `tests/unit/versioningconfig.py`.
- Build `Tags` with `Project` "Project One" and `User` "jsmith"; marshal a wrapping `Tagging`.
- Unmarshal a two-pair `TagSet` document, marshal it, expect no exception.
