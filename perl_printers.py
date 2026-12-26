import gdb.printing
import sys
import traceback

gdb.write("startup\n")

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
SVf_OK = (SVf_IOK|SVf_NOK|SVf_POK|SVf_ROK|SVp_IOK|SVp_NOK|SVp_POK|SVpgv_GP)

SVf_VALUE_BITS = [ SVf_IOK, SVf_NOK, SVf_POK ]

# typenames = {
#     SVt_NULL: "NULL",
#     SVt_IV: "IV",
#     SVt_NV: "NV",
#     SVt_PV: "PV",
#     SVt_INVLIST: "INVLIST",
#     SVt_PVIV: "PVIV",
#     SVt_PVNV: "PVNV",
#     SVt_PVMG: "PVMG",
#     SVt_REGEXP: "REGEXP",
#     SVt_PVGV: "PVGV",
#     SVt_PVLV: "PVLV",
#     SVt_PVAV: "PVAV",
#     SVt_PVHV: "PVHV",
#     SVt_PVCV: "PVCV",
#     SVt_PVFM: "PVFM",
#     SVt_PVIO: "PVIO",
#     SVt_PVOBJ: "PVOBJ",
# }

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
        #gdb.write(f"type '{ typenames }'\nkey { svtype }\n")
        # return typenames.get(svtype, f"UNKNOWN{svtype}")
        if svtype < len(typenames):
            return typenames[svtype]
        else:
            return f"UNKNOWN{svtype}"

    def _flags(self):
        return self._val['sv_flags']
    
    def sv_ok(self):
        return (self._flags() & SVf_OK) != 0

    def sv_rok(self):
        return (self._flags() & SVf_ROK) != 0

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
        return "PV"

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
        try:
            return f"{self.sv_typename()}({self._string()})"
        except Exception:
            return traceback.format_exc()

    def display_hint(self):
        return None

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
        return SvPrinter(val, is_pointer)
    return None

gdb.pretty_printers.append(lookup_perl)
