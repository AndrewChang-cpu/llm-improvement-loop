# Bucket and object tagging: set, get, and delete

## Data model
- Tagging document: root `Tagging` in the S3 namespace; optional `TagSet` child; `Tag` children with `Key` and `Value`, written by `Tags.toxml`.
- Omit `TagSet` when tags are None or empty; empty Tags may be set. The root is always `Tagging`, never `TagSet`.

## API contracts
- Module `minio.tagging`, class `Tagging`: constructor takes `tags` and stores it. Read-only property `tags` returns it.
- `Tagging.fromxml`: takes an element; `tags` is None when there is no `TagSet` child or no `Tag` under it; otherwise `Tags.fromxml` on `TagSet`.
- `Tagging.toxml`: ignores its argument (marshal passes None); returns a new `Tagging` root.
- Module `minio.commonconfig`, class `Tags`: classmethod `new_bucket_tags` returns an empty `Tags` with the bucket limit, docstring "Create new bucket tags."; classmethod `new_object_tags` returns an empty `Tags` with the object limit (object flag True), docstring "Create new object tags."
- Class `Minio`, public methods, exact names and parameter order:
  - `delete_bucket_tags`: `bucket_name`; returns None.
  - `get_bucket_tags`: `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
  - `set_bucket_tags`: `bucket_name`, `tags`; returns None.
  - `delete_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns None.
  - `get_object_tags`: `bucket_name`, `object_name`, `version_id` (default None); returns as `get_bucket_tags`.
  - `set_object_tags`: `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Validation order: `check_bucket_name` on `bucket_name`; object methods then `check_non_empty_string` on `object_name`; set methods then raise ValueError "tags must be Tags type" when tags is not a `Tags` instance.
- Getters return the unmarshalled `Tagging`'s `tags` property value; re-raise any S3Error whose code is not NoSuchTagSet.
- Object methods add `versionId` query parameter only when `version_id` is truthy.

## Implementation constraints
- Serialize by marshalling a `Tagging` built from tags; parse by unmarshalling the response body as `Tagging`. Never pass an ElementTree element to marshal (AttributeError).
- Use existing `marshal`/`unmarshal` from `.xml`; add no `ET.tostring`, `ET.fromstring`, or tag-specific helpers in `minio/api.py`.
- Send requests only through existing `_execute`; `query_params` includes `tagging` as an empty string; object methods pass `object_name`.
- Content-MD5 on every PUT: `md5sum_hash` of the marshalled body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged. Add no dependency; do not edit `minio/__init__.py`.

## Module architecture
- `minio/tagging.py`: new file containing only `Tagging`, with the license header and docstring "Tagging for bucket and object." like neighbors; imports `Tags` from `.commonconfig` and `Element`, `SubElement`, `find` from `.xml`.
- `minio/commonconfig.py`: two `Tags` classmethods after `__setitem__`, before `fromxml`.
- `minio/api.py`: `from .commonconfig import Tags` before the `.credentials` import; `from .tagging import Tagging` before the `.thread_pool` import; six methods after `set_bucket_lifecycle`, before `_list_objects`: bucket methods (delete, get, set), then object methods (delete, get, set).

## Documentation
- Docstrings follow `set_bucket_lifecycle` reST style: summary, `:param` lines, `:return:` on getters, `Example::` block.
- `docs/API.md`: six API index rows in the matching bucket or object column; bucket sections after `set_bucket_lifecycle`; object sections after `remove_objects`, before "## 4. Presigned operations"; same format as neighbors.
- `examples/`: six new files `delete_bucket_tags.py`, `get_bucket_tags.py`, `set_bucket_tags.py`, `delete_object_tags.py`, `get_object_tags.py`, `set_object_tags.py`, using the header and dummy values of `examples/get_bucket_lifecycle.py`, bucket `my-bucketname`, object `my-objectname`, and `Project` = `Project One`, `User` = `jsmith` for set examples.

## Test requirements
- New `tests/unit/tagging.py`: lines 1-15 of `tests/unit/versioningconfig.py` copied verbatim; class `TaggingTest`, method `test_tagging`.
- Build `Tags` with `Project` = "Project One" and `User` = "jsmith"; marshal a `Tagging` wrapping it.
- Unmarshal `Tagging` from a document with a `TagSet` holding key1/value1 and key2/value2; marshal the result; expect no exception.
- Do not modify or delete existing unit tests.
