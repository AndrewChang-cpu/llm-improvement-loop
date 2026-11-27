Added module level getattr to get version

Implements a `__version__`, so you can do the following:

```
>>> import textual
>>> textual.__version__
'0.10.0'
```

Fixes https://github.com/Textualize/textual/issues/1287
