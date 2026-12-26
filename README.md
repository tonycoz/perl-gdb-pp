# Pretty Printing for Perl types in GDB

At this point I'm still implementing SV, but I plan to add more over
time.

Be aware I haven't written much Python and this is all the `gdb`
plugin code I've written, so it's a mess.

Expect bugs, many bugs.

# Using it

Preferably the perl you're debugging has been built with `-ggdb3` to
expose macros to gdb.

```
$ gdb -x ./perl-gdbinit --args ~/perl/v5.42.0-debug/bin/perl -e study
...
(gdb) p PL_sv_yes
$1 = PVNV(IV: 1, NV: 1.0, PV: "1" CUR: 1 , pIOK, pNOK, pPOK, READONLY, IsCOW)
```

# Testing it

The perl specified by `GDBPERL` must be built with `-ggdb3`.

```
$ GDBPERL=/home/tony/perl/v5.42.0-debug/bin/perl make test
```
