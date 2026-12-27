import gdb.printing
import sys
import traceback
import re

gdb.write("perl_printers...\n")

SVt_MASK = 0x1f
SVt_NULL = 0
SVt_IV = 1
SVt_NV = 2
SVt_PV = 3
SVt_INVLIST = 4
SVt_PVIV = 5
SVt_PVNV = 6
SVt_PVMG = 7
SVt_REGEXP = 8
SVt_PVGV = 9
SVt_PVLV = 10
SVt_PVAV = 11
SVt_PVHV = 12
SVt_PVCV = 13
SVt_PVFM = 14
SVt_PVIO = 15
SVt_PVOBJ = 16

SVf_IOK = 0x100
SVf_NOK = 0x200
SVf_POK = 0x400
SVf_ROK = 0x800
SVp_IOK = 0x00001000
SVp_NOK	= 0x00002000
SVp_POK = 0x00004000
SVp_SCREAM = 0x00008000
SVs_VMG = SVp_SCREAM
SVphv_CLONEABLE = SVp_SCREAM
SVpgv_GP = SVp_SCREAM
SVTYPEMASK = 0xff
SVf_PROTECT = 0x00010000
SVs_PADTMP = 0x00020000
SVs_PADSTALE = 0x00040000
SVs_TEMP = 0x00080000
SVs_OBJECT = 0x00100000
SVs_GMG = 0x00200000
SVs_SMG = 0x00400000
SVs_RMG = 0x00800000
SVf_FAKE = 0x01000000
SVf_OOK = 0x02000000
SVf_BREAK = 0x04000000
SVf_READONLY = 0x08000000
SVf_IsCOW = 0x10000000
SVf_UTF8 = 0x20000000
SVppv_STATIC = 0x40000000
SVf_IVisUV = 0x80000000
SVprv_WEAKREF = 0x80000000

SVf_OK = (SVf_IOK|SVf_NOK|SVf_POK|SVf_ROK|SVp_IOK|SVp_NOK|SVp_POK|SVpgv_GP)

SVf_VALUE_BITS = [ SVf_IOK, SVf_NOK, SVf_POK ]

typenames = [
    "NULL",
    "IV",
    "NV",
    "PV",
    "INVLIST",
    "PVIV",
    "PVNV",
    "PVMG",
    "REGEXP",
    "PVGV",
    "PVLV",
    "PVAV",
    "PVHV",
    "PVCV",
    "PVFM",
    "PVIO",
    "PVOBJ",
]

other_flags = [
    [ SVp_IOK, "pIOK" ],
    [ SVp_NOK, "pNOK" ],
    [ SVp_POK, "pPOK" ],
    [ SVs_VMG, "VMG" ],
    [ SVs_PADTMP, "PADTMP" ],
    [ SVs_PADSTALE, "PADSTALE" ],
    [ SVs_TEMP, "TEMP" ],
    [ SVs_OBJECT, "OBJECT" ],
    [ SVs_GMG, "GMG" ],
    [ SVs_SMG, "SMG" ],
    [ SVs_RMG, "RMG" ],
    [ SVf_OOK, "OOK" ],
    [ SVf_BREAK, "BREAK" ],
    [ SVf_READONLY, "READONLY" ],
    [ SVf_IsCOW, "IsCOW" ],
    [ SVf_UTF8, "UTF8" ],
    [ SVf_IVisUV, "IVisUV" ],
]

#for k,v in typenames.items():
#    gdb.write(f"{k}:{v}\n")

class SvPrinter(gdb.ValuePrinter):
    "Print SV types"

    def __init__(self, val, is_pointer):
        self._val = val
        self._is_pointer = is_pointer

    def _type(self):
        return self._flags() & SVt_MASK

    def sv_typename(self):
        svtype = self._type()
        if svtype < len(typenames):
            return typenames[svtype]
        else:
            return f"UNKNOWN-{svtype}"

    def _flags(self):
        return self._val['sv_flags']
    
    def sv_ok(self):
        return (self._flags() & SVf_OK) != 0

    def sv_rok(self):
        return (self._flags() & SVf_ROK) != 0

    def _isGV_with_GP(self):
        return ((self._type() == SVt_PVGV or self._type() == SVt_PVLV) and
                (self._flags() & (SVp_POK | SVpgv_GP)) == SVpgv_GP)

    # scalar SVs
    def simple_sv(self):
        if not self.sv_ok():
            return "undef"
        elif self.sv_rok():
            return "REF"
        else:
            return self.value_sv()

    def _any(self, typename):
        type = gdb.lookup_type(typename).pointer()
        return self._val['sv_any'].cast(type);

    def _value_iv(self):
        any = self._any("XPVIV");
        return f"IV: { int(any['xiv_u']['xivu_iv']) }"

    def _value_nv(self):
        any = self._any("XPVNV");
        nv = f"NV: { float(any['xnv_u']['xnv_nv']) }"
        return nv

    def _value_pv(self):
        any = self._any("XPV")
        fields = any.dereference().type.fields()
        #for f in fields:
        #    gdb.write(f"name { f.name }\n")
        len = int(any['xpv_cur'])
        enc = "utf-8" if self._flags() & SVf_UTF8 else "iso-8859-1"
        if len > 20:
            s = f"{ self._val['sv_u']['svu_pv'].string() }..."
        else:
            s = self._val['sv_u']['svu_pv'].string()
        return f"PV: \"{s}\" CUR: {len} "

    def value_sv(self):
        vals = [];
        flags = self._flags()
        for bit in SVf_VALUE_BITS:
            if (flags & bit) != 0:
                if bit == SVf_IOK:
                    item = self._value_iv()
                elif bit == SVf_NOK:
                    item = self._value_nv()
                elif bit == SVf_POK:
                    item = self._value_pv()
                else:
                    item = "unknown"
                vals.append(item)
        for bit in other_flags:
            if (flags & bit[0]) != 0:
                vals.append(bit[1])
        return ", ".join(vals)

    def _string(self):
        type = self._type()
        if type == SVTYPEMASK:
            return "FREED"
        elif type < SVt_REGEXP:
            return self.simple_sv()
        else:
            return "BIGGER"

    def to_string(self):
        #gdb.write(f"to string { self._val.type }\n");
        pprefix = "*" if self._is_pointer else ""
        try:
            return f"{pprefix}{self.sv_typename()}({self._string()})"
        except Exception:
            return traceback.format_exc()

    def display_hint(self):
        return None

class NullSvPrinter(gdb.ValuePrinter):
    def __init__(self, is_pointer):
        self._is_pointer = is_pointer

    def to_string(self):
        if self._is_pointer:
            return "*NullSv"
        else:
            return "NullSv"

class AvPrinter(SvPrinter):
    "Print AVs"
    def _string(self):
        any = self._any("XPVAV");
        return f"FILL: { any['xav_fill'] } ALLOC: { any['xav_max'] }"

class HvPrinter(SvPrinter):
    "Print HVs"
    def _string(self):
        any = self._any("XPVHV");
        return f"KEYS: { any['xhv_keys'] } MAX: { any['xhv_max'] }"

class CvPrinter(SvPrinter):
    "Print CVs"
    def _string(self):
        any = self._any("XPVCV");
        return "WIP: CODE"

class GvPrinter(SvPrinter):
    "Print GVs"
    def _string(self):
        any = self._any("XPVGV");
        gp = any['sv_u']['svu_gp']
        return "WIP: GVwithGP"

def lookup_perl(val):
    is_pointer = False
    type = val.type
    code = val.type.code
    if code == gdb.TYPE_CODE_PTR:
        type = type.target()
        is_pointer = True
    type_name = type.name
    #gdb.write(f"type tag <{ type_name }> \n")
    svre = re.compile("^(SV|AV|HV|GV)( \\*)?$")
    if svre.match(str(type)):
        if is_pointer:
            obj = val.dereference()
            address = obj.address;
            if address == 0:
                return NullSvPrinter(is_pointer)
        o = SvPrinter(val, is_pointer)
        if o._type() == SVt_PVAV:
            o = AvPrinter(val, is_pointer)
        elif o._type() == SVt_PVHV:
            o = HvPrinter(val, is_pointer)
        elif o._type() == SVt_PVCV:
            o = CvPrinter(val, is_pointer)
        elif o._isGV_with_GP():
            o = GvPrinter(val, is_pointer)
        return o
    return None

gdb.pretty_printers.append(lookup_perl)
