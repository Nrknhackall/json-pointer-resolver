# JSON Pointer Resolver

Resolve an [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901) JSON Pointer against a UTF-8 JSON document and print the addressed value as JSON. Supports object members, array indexes, empty property names, and the `~0`/`~1` escape sequences.

Output keeps ordinary Unicode readable and escapes lone surrogate code points so accepted JSON input always produces valid UTF-8-compatible JSON text.

## Requirements

- Python 3.11 or later
- No dependencies or network access

## Usage

```powershell
py json_pointer_resolver.py document.json "/users/0/name"
py json_pointer_resolver.py document.json "/a~1b/m~0n"
py json_pointer_resolver.py document.json ""
```

Use the empty pointer to select the document root. Missing members, invalid escapes, unsupported array indexes, and malformed JSON return exit code `2` with an explanatory message.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```
