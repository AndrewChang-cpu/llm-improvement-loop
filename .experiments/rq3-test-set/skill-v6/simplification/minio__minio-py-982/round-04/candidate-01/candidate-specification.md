## Data model
- Root `Tagging` (S3 namespace) with optional `TagSet` and `Tag` children holding `Key` and `Value`, written by `Tags.toxml`.
- Omit `TagSet` when tags are None or empty.

## API contracts
- `minio.tagging.Tagging`: the constructor stores `tags`, exposed as a read-only property.
- `Tagging.fromxml`: `tags` is None without a `TagSet` child or a `Tag` under it; otherwise `Tags.fromxml` parses `TagSet`.
- `Tagging.toxml`: ignores its argument and returns a new `Tagging` root.
- `minio.commonconfig.Tags` classmethods: `new_bucket_tags` returns empty `Tags` with the bucket limit, docstring "Create new bucket tags."; `new_object_tags` returns empty `Tags` with the object limit and object flag True, docstring "Create new object tags."
- `Minio` methods, exact names and parameters:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: same parameters; returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validate `bucket_name` with `check_bucket_name`; object methods also validate `object_name` with `check_non_empty_string`. Set methods raise ValueError "tags must be Tags type" if tags is not `Tags`.
- Getters return the unmarshalled `tags` property and re-raise S3Error codes except NoSuchTagSet.
- Object methods send `versionId` only when `version_id` is truthy.

## Implementation constraints
- Serialize a `Tagging` built from tags, passing the `toxml` object, not an ElementTree element. Parse responses by unmarshalling as `Tagging`.
- Use existing `marshal` and `unmarshal` from `.xml`. Add no `ET` calls or helpers to `minio/api.py`.
- Send requests through `_execute` with an empty `tagging` query parameter.
- Send Content-MD5 on every PUT, computed by `md5sum_hash` over the body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged.

## Module architecture
- `minio/tagging.py`: new, with license header, docstring "Tagging for bucket and object.", imports `Tags`, `Element`, `SubElement`, `find`.
- `minio/commonconfig.py`: the two `Tags` classmethods go after `__setitem__`.
- `minio/api.py`: six methods after `set_bucket_lifecycle`, in the order listed.

## Documentation
- Use reST docstrings like `set_bucket_lifecycle`.
- `docs/API.md`: six index rows; bucket sections after `set_bucket_lifecycle`, object sections before "## 4. Presigned operations".
- `examples/`: six `<operation>_<bucket|object>_tags.py` files modeled on `examples/get_bucket_lifecycle.py`.

## Test requirements
- New `tests/unit/tagging.py`: class `TaggingTest`, method `test_tagging`, header from `tests/unit/versioningconfig.py`.
- Build `Tags` with `Project` "Project One" and `User` "jsmith"; marshal a wrapping `Tagging`.
- Unmarshal a two-pair `TagSet` document, marshal the result, expect no exception.
