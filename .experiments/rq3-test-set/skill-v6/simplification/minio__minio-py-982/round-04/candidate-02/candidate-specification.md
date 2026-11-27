# Bucket and object tagging

## API contracts
- `minio.tagging.Tagging`: constructor stores `tags`, exposed as a read-only property.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or a `Tag` under it; otherwise `Tags.fromxml` parses `TagSet`.
- `Tagging.toxml`: ignores its argument and returns a new `Tagging` root with optional `TagSet` and `Tag` children holding `Key` and `Value`; omit `TagSet` when tags are None or empty.
- `minio.commonconfig.Tags` classmethods: `new_bucket_tags` returns empty `Tags` with bucket limit, docstring "Create new bucket tags."; `new_object_tags` returns empty `Tags` with object limit and object flag True, docstring "Create new object tags."
- `Minio` methods, exact names and parameter order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: same parameters; returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Object methods send `versionId` only when `version_id` is truthy.
- Validation: `check_bucket_name` on `bucket_name`; object methods also call `check_non_empty_string` on `object_name`; set methods raise ValueError "tags must be Tags type" for non-`Tags` input.
- Getters return the unmarshalled `tags` and re-raise S3Error codes except NoSuchTagSet.

## Implementation constraints
- Marshal a `Tagging` built from tags via a `toxml` object, not an ElementTree element; unmarshal responses as `Tagging`.
- Reuse `marshal` and `unmarshal` from `.xml`; add no `ET` calls or helpers in `minio/api.py`.
- Send requests only through `_execute` with an empty `tagging` query parameter.
- Send Content-MD5 on every PUT, computed by `md5sum_hash` over the body.
- Do not change `Tags.__init__`, `Tags.__setitem__`, or `Tags.fromxml`.

## Module architecture
- `minio/tagging.py`: new file with `Tagging`, license header, docstring "Tagging for bucket and object."; imports `Tags`, `Element`, `SubElement`, `find`.
- `minio/commonconfig.py`: the two `Tags` classmethods go after `__setitem__`.
- `minio/api.py`: six methods after `set_bucket_lifecycle`, in listed order.

## Documentation
- Docstrings use `set_bucket_lifecycle`'s reST style.
- `docs/API.md`: six index rows; bucket sections after `set_bucket_lifecycle`, object sections before "## 4. Presigned operations".
- `examples/`: six `<operation>_<bucket|object>_tags.py` files modeled on `examples/get_bucket_lifecycle.py`.

## Test requirements
- New `tests/unit/tagging.py` (`TaggingTest.test_tagging`), header copied from `tests/unit/versioningconfig.py`.
- Build `Tags` with `Project` = "Project One" and `User` = "jsmith"; marshal a `Tagging` wrapping it.
- Unmarshal a two-pair `TagSet` document, marshal the result, expect no exception.
