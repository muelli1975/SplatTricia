import hashlib
import types
def signature(code):
    def canonical(value):
        if isinstance(value, types.CodeType):
            return (value.co_code, value.co_exceptiontable, value.co_names, value.co_varnames, value.co_flags,
                    value.co_argcount, value.co_kwonlyargcount, value.co_posonlyargcount,
                    value.co_freevars, value.co_cellvars, tuple(canonical(c) for c in value.co_consts))
        if isinstance(value, frozenset):
            return ('set', tuple(sorted(repr(canonical(v)) for v in value)))
        if isinstance(value, tuple):
            return tuple(canonical(v) for v in value)
        return value
    return hashlib.sha256(repr(canonical(code)).encode()).hexdigest()
