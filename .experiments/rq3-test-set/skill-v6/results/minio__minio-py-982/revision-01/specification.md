# Bucket and object tagging: set, get, and delete

## Data model
- Tagging document: root `Tagging` in the S3 namespace; optional `TagSet` child; `Tag` children written by `Tags.toxml`.
- Root has no `TagSet` child when tags are None or empty.
- Root stays `Tagging` for non-empty tags (intended); never make `TagSet` the root.

## API contracts
Module `minio.tagging`, class `Tagging`:
- `Tagging(tags)` stores tags; `tags` is a read-only property returning them, not a callable.
- Classmethod `fromxml(element)`: `tags` is None when there is no `TagSet` child or no `Tag` under it; otherwise `Tags.fromxml` on `TagSet`.
- `toxml(element)`: argument is ignored (marshal passes None); returns a new `Tagging` root per Data model.

Module `minio.commonconfig`, class `Tags`:
- Classmethod `new_bucket_tags`: returns an empty `Tags` with the bucket limit; docstring "Create new bucket tags."
- Classmethod `new_object_tags`: returns an empty `Tags` with the object limit (object flag True); docstring "Create new object tags."

Class `Minio`, public methods, exact names:
- `delete_bucket_tags`: parameter `bucket_name`; returns None.
- `get_bucket_tags`: parameter `bucket_name`; returns `Tags`, or None on NoSuchTagSet or when no `Tag` child exists.
- `set_bucket_tags`: parameters `bucket_name`, `tags`; returns None.
- `delete_object_tags`: parameters `bucket_name`, `object_name`, `version_id` (default None); returns None.
- `get_object_tags`: parameters `bucket_name`, `object_name`, `version_id` (default None); returns `Tags` or None as the bucket getter.
- `set_object_tags`: parameters `bucket_name`, `object_name`, `tags`, `version_id` (default None); returns None.
- Bucket methods validate `bucket_name` with `check_bucket_name`; object methods also validate `object_name` with `check_non_empty_string`.
- Set methods raise ValueError with text `tags must be Tags type` when tags is not a `Tags` instance.
- Object methods add query parameter `versionId` only when `version_id` is truthy.
- Getters re-raise any S3Error whose code is not NoSuchTagSet.

## Implementation constraints
- Serialize by marshalling a `Tagging` object built from tags; parse by unmarshalling the response body as `Tagging`.
- Never pass an ElementTree element to marshal; it needs an object with `toxml`, otherwise AttributeError.
- No `ET.tostring`, `ET.fromstring`, or tag-specific helper functions in `minio/api.py`.
- Send requests only through the existing `_execute` helper; `query_params` includes `tagging` as an empty string; object methods pass `object_name`.
- Content-MD5 on every PUT: `md5sum_hash` of the marshalled body.
- Leave `Tags.__init__`, `Tags.__setitem__`, and `Tags.fromxml` unchanged; `fromxml` gets no new parameter.
- Add no dependency; do not edit `minio/__init__.py`.

## Module architecture
- `minio/tagging.py`: new file; contains only `Tagging`; license header and docstring "Tagging for bucket and object." as neighbors; imports `Tags` from `.commonconfig` and `Element`, `SubElement`, `find` from `.xml`.
- `minio/commonconfig.py`: two `Tags` classmethods after `__setitem__`, before `fromxml`.
- `minio/api.py`: `from .commonconfig import Tags` after the `from . import` line, before `.credentials`; `from .tagging import Tagging` after `.sse`, before `.thread_pool`.
- `minio/api.py`: six methods after `set_bucket_lifecycle`, before `_list_objects`; bucket methods (delete, get, set) first, then object methods (delete, get, set).

## Workflows
- Set: check names; check tags type; marshal; PUT.
- Get: check names; GET; unmarshal; return tags, or None on NoSuchTagSet.
- Delete: check names; DELETE; return None.
- Setting empty Tags is allowed; the body is a `Tagging` root with no `TagSet` child.

## Documentation
- Each new method docstring follows the reST style of `set_bucket_lifecycle`: summary, `:param` lines, `:return:` on getters, `Example::` block.
- `docs/API.md`: six rows in the API index table, object methods in the object column, bucket methods in the bucket column, same format as neighbors.
- `docs/API.md`: bucket sections (delete, get, set) after the `set_bucket_lifecycle` section; object sections (delete, get, set) after the `remove_objects` section, before "## 4. Presigned operations"; same format as neighbors.
- `examples/`: six new files `delete_bucket_tags.py`, `get_bucket_tags.py`, `set_bucket_tags.py`, `delete_object_tags.py`, `get_object_tags.py`, `set_object_tags.py`, with the header and dummy values of `examples/get_bucket_lifecycle.py`.
- Examples use bucket `my-bucketname` and object `my-objectname`; set examples build tags with the matching factory, `Project` = `Project One`, `User` = `jsmith`.

## Test requirements
- New `tests/unit/tagging.py`: class `TaggingTest`, method `test_tagging`.
- Build `Tags` with `Project` = "Project One" and `User` = "jsmith"; marshal a `Tagging` wrapping it.
- Unmarshal `Tagging` from a document with a `TagSet` holding key1/value1 and key2/value2; marshal the result; expect no exception.
- Do not modify or delete existing unit tests.
