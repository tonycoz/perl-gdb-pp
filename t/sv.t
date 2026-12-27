#!perl
use v5.36;
use Test::More;
use lib "t/lib";
use GdbTesting qw(run_gdb);

my $out = run_gdb(<<'CODE',
our @av = qw(1 2 3);
our %hv = ( a => 1, b => 2 );
our $iv = 113;
our $nv = 3.1415;
our $pv = "Hello";
our $utf8 = "\x{100}";
study
CODE
                  [
                   "b Perl_pp_study",
                   "r",
                   "p PL_sv_undef",
                   "call get_av(\"av\", 0)",
                   "call get_hv(\"hv\", 0)",
                   "p &PL_sv_zero",
                   "p PL_sv_yes",
                   "call get_sv(\"iv\", 0)",
                   "call get_sv(\"nv\", 0)",
                   "call get_sv(\"pv\", 0)",
                   'p *$6',
                   "call get_sv(\"utf8\", 0)",
                   "call get_sv(\"unknown\", 0)",
                   'p/x $11',
                   "q"
                  ]);
 SKIP:
{
    skip "Failed to run", 1
        unless $out;
    like($out, qr/\$1 = NULL\(undef\)/, "simple undef");
    like($out, qr/\$2 = \*PVAV\(FILL: 2/, "ptr array");
    like($out, qr/\$3 = \*PVHV\(KEYS: 2/, "ptr hash");
    like($out, qr/\$4 = \*\w+\(IV: 0, NV: 0\.0/, "ptr sv_zero");
    like($out, qr/\$5 = \w+\(IV: 1, NV: 1\.0/, "sv_yes");
    like($out, qr/\$6 = \*\w+\(IV: 113/, "IV ptr 113");
    like($out, qr/\$7 = \*\w+\(NV: 3\.1415/, "NV ptr 3.1415");
    like($out, qr/\$8 = \*\w+\(PV: "Hello" CUR: 5/, "PV ptr Hello");
    like($out, qr/\$9 = \w+\(IV: 113/, "IV 113");
    like($out, qr/\$10 = \*\w+\(PV: "\x{100}"/, "PV ptr utf8");
    like($out, qr/\$11 = \*NullSv/, "NULL SV pointer");
    like($out, qr/\$12 = 0x0/, "p/x NULL SV pointer");
}

done_testing;
