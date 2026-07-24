import json
from enum import Enum
class FieldInfo:
    def __init__(self, default=None, default_factory=None): self.default=default; self.default_factory=default_factory
def Field(default=None, default_factory=None, **kwargs): return FieldInfo(default, default_factory)
def field_validator(*fields, **kwargs):
    def deco(fn): fn.__field_validator_fields__=fields; return fn
    return deco
HttpUrl=str
class BaseModel:
    def __init__(self, **data):
        anns={}
        for cls in reversed(self.__class__.mro()): anns.update(getattr(cls,'__annotations__',{}))
        for k,v in anns.items():
            if k in data: val=data[k]
            else:
                default=getattr(self.__class__,k,None)
                if isinstance(default, FieldInfo): val=default.default_factory() if default.default_factory else default.default
                elif default is not None: val=default
                elif 'None' in str(v): val=None
                else: raise TypeError(f'Missing required field {k}')
            setattr(self,k,self._coerce(v,val))
        for name, descriptor in self.__class__.__dict__.items():
            raw = descriptor.__func__ if isinstance(descriptor, classmethod) else descriptor
            fields=getattr(descriptor,'__field_validator_fields__',()) or getattr(raw,'__field_validator_fields__',())
            if not fields:
                continue
            fn = getattr(self.__class__, name)
            for f in fields:
                if hasattr(self,f): setattr(self,f,fn(getattr(self,f)))
    @classmethod
    def _coerce(cls, typ, val):
        origin=getattr(typ,'__origin__',None); args=getattr(typ,'__args__',())
        if isinstance(typ,type) and issubclass(typ,Enum) and not isinstance(val,typ): return typ(val)
        if isinstance(typ,type) and issubclass(typ,BaseModel) and isinstance(val,dict): return typ(**val)
        if origin is list and args and isinstance(val,list): return [cls._coerce(args[0],x) for x in val]
        if origin is dict and args and isinstance(val,dict): return {k:cls._coerce(args[1],v) for k,v in val.items()}
        return val
    @classmethod
    def model_validate(cls, data): return cls(**data)
    def model_dump(self, mode=None):
        def conv(x):
            if isinstance(x,BaseModel): return x.model_dump(mode=mode)
            if isinstance(x,Enum): return x.value
            if isinstance(x,list): return [conv(i) for i in x]
            if isinstance(x,dict): return {k:conv(v) for k,v in x.items()}
            return x
        anns={}
        for c in reversed(self.__class__.mro()): anns.update(getattr(c,'__annotations__',{}))
        return {k:conv(getattr(self,k)) for k in anns if hasattr(self,k)}
    def model_dump_json(self): return json.dumps(self.model_dump())
